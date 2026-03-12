"""
Gemini AI CV Verification Service
Uses Google Gemini to analyze and verify uploaded CVs,
providing intelligent quality assessment, skill verification,
and improvement recommendations.

Uses the 'google-genai' SDK (compatible with Python 3.14+).
"""

import os
import json
import re
from google import genai
from dotenv import load_dotenv

load_dotenv()


class GeminiCVService:
    """Service for AI-powered CV analysis using Google Gemini"""

    def __init__(self):
        api_key = os.environ.get('GEMINI_API_KEY')
        if not api_key:
            raise ValueError("GEMINI_API_KEY not found in environment variables")

        self.client = genai.Client(api_key=api_key)
        self.model_id = 'gemini-2.0-flash'

    def analyze_cv(self, raw_text):
        """
        Send CV text to Gemini for intelligent verification and analysis.
        Returns structured analysis or fallback on failure.
        """
        try:
            prompt = self._build_analysis_prompt(raw_text)
            response = self.client.models.generate_content(
                model=self.model_id,
                contents=prompt
            )

            # Extract the text response
            response_text = response.text.strip()

            # Parse the JSON from the response
            analysis = self._parse_response(response_text)

            if analysis:
                print("✓ Gemini AI analysis completed successfully")
                return analysis
            else:
                print("⚠ Gemini returned unparseable response, using fallback")
                return self._fallback_analysis()

        except Exception as e:
            print(f"⚠ Gemini AI analysis failed: {str(e)}")
            return self._fallback_analysis()

    def _build_analysis_prompt(self, cv_text):
        """Build the structured prompt for Gemini CV analysis"""
        return f"""You are an expert CV/Resume analyst and career advisor. Analyze the following CV text and provide a comprehensive verification report.

IMPORTANT: Respond ONLY with valid JSON, no markdown formatting, no code blocks, no extra text.

CV TEXT:
---
{cv_text[:8000]}
---

Provide your analysis as a JSON object with EXACTLY this structure:
{{
    "quality_score": <number 0-100 representing overall CV quality>,
    "professional_summary": "<2-3 sentence AI-generated professional summary of the candidate>",
    "experience_level": "<one of: Entry Level, Junior, Mid-Level, Senior, Lead, Executive>",
    "estimated_experience_years": <number>,
    "verified_skills": [
        {{
            "skill_name": "<skill>",
            "proficiency": "<Beginner|Intermediate|Advanced|Expert>",
            "evidence": "<brief evidence found in CV>"
        }}
    ],
    "strengths": [
        "<strength 1>",
        "<strength 2>",
        "<strength 3>"
    ],
    "improvement_suggestions": [
        {{
            "area": "<area to improve>",
            "suggestion": "<specific actionable recommendation>",
            "priority": "<High|Medium|Low>"
        }}
    ],
    "ats_tips": [
        "<ATS optimization tip 1>",
        "<ATS optimization tip 2>",
        "<ATS optimization tip 3>"
    ],
    "is_valid_cv": <true if this appears to be a genuine CV/resume, false otherwise>,
    "verification_notes": "<brief notes on the CV's authenticity and completeness>"
}}

Be thorough but concise. Focus on actionable insights. Limit verified_skills to the top 15 most relevant skills found. Provide 3-5 improvement suggestions."""

    def _parse_response(self, response_text):
        """Parse Gemini's response into structured data"""
        # Try direct JSON parsing
        try:
            return json.loads(response_text)
        except json.JSONDecodeError:
            pass

        # Try extracting JSON from markdown code blocks
        try:
            json_match = re.search(r'```(?:json)?\s*\n?(.*?)\n?\s*```', response_text, re.DOTALL)
            if json_match:
                return json.loads(json_match.group(1).strip())
        except (json.JSONDecodeError, AttributeError):
            pass

        # Try finding JSON object in the response
        try:
            start = response_text.index('{')
            end = response_text.rindex('}') + 1
            json_str = response_text[start:end]
            return json.loads(json_str)
        except (ValueError, json.JSONDecodeError):
            pass

        return None

    def _fallback_analysis(self):
        """Return a fallback response when Gemini is unavailable"""
        return {
            "quality_score": None,
            "professional_summary": "AI analysis is temporarily unavailable. Your CV has been uploaded and parsed successfully using our standard analysis.",
            "experience_level": None,
            "estimated_experience_years": None,
            "verified_skills": [],
            "strengths": [],
            "improvement_suggestions": [],
            "ats_tips": [],
            "is_valid_cv": True,
            "verification_notes": "AI verification was skipped. Standard parsing completed successfully.",
            "ai_available": False
        }
