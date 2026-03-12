"""
OpenRouter AI CV Analysis Service
Uses OpenRouter API to analyze CVs with AI,
replacing traditional regex/library-based parsing with intelligent extraction.
"""

import json
import re
import time
import requests

OPENROUTER_API_KEY = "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"
OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"
OPENROUTER_APP_REFERER = "http://localhost:5000"
OPENROUTER_APP_TITLE = "SkillMatrix"


class OpenRouterCVService:
    """Service for AI-powered CV parsing and analysis using OpenRouter"""

    def __init__(self):
        self.api_key = OPENROUTER_API_KEY
        self.api_url = OPENROUTER_API_URL
        self.model = "deepseek/deepseek-chat-v3-0324"

    def _call_openrouter(self, prompt, max_tokens=4000):
        """Make a request to OpenRouter API with retry on rate limit"""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": OPENROUTER_APP_REFERER,
            "X-OpenRouter-Title": OPENROUTER_APP_TITLE,
        }
        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "system",
                    "content": "You are an expert CV/Resume analyst. Always respond with valid JSON only, no markdown, no code blocks, no extra text."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "max_tokens": max_tokens,
            "temperature": 0.1,
            "response_format": {"type": "json_object"},
            "plugins": [
                {"id": "response-healing"}
            ],
        }

        max_retries = 3
        for attempt in range(max_retries):
            response = requests.post(
                self.api_url,
                headers=headers,
                json=payload,
                timeout=120
            )
            if response.status_code == 429:
                wait_time = 2 ** (attempt + 1)
                print(f"⏳ Rate limited, retrying in {wait_time}s (attempt {attempt + 1}/{max_retries})")
                time.sleep(wait_time)
                continue
            if not response.ok:
                try:
                    error_payload = response.json()
                    error_message = error_payload.get("error", {}).get("message") or response.text
                except ValueError:
                    error_message = response.text
                raise Exception(f"OpenRouter request failed ({response.status_code}): {error_message}")
            response.raise_for_status()
            data = response.json()

            if "choices" in data and len(data["choices"]) > 0:
                return data["choices"][0]["message"]["content"].strip()
            raise Exception("No response from OpenRouter API")

        raise Exception("Rate limited after multiple retries")

    def _parse_json_response(self, response_text):
        """Parse JSON from AI response, handling various formats"""
        if not response_text:
            return None

        cleaned_text = response_text.strip()

        # Try direct JSON parsing
        try:
            return json.loads(cleaned_text)
        except json.JSONDecodeError:
            pass

        # Try extracting from markdown code blocks
        try:
            json_match = re.search(r'```(?:json)?\s*\n?(.*?)\n?\s*```', cleaned_text, re.DOTALL)
            if json_match:
                return json.loads(json_match.group(1).strip())
        except (json.JSONDecodeError, AttributeError):
            pass

        # Try common cleanup for slightly malformed JSON
        try:
            normalized = cleaned_text
            normalized = re.sub(r'^```(?:json)?\s*', '', normalized)
            normalized = re.sub(r'\s*```$', '', normalized)
            normalized = normalized.replace('“', '"').replace('”', '"').replace("‘", "'").replace("’", "'")
            normalized = re.sub(r',\s*([}\]])', r'\1', normalized)
            return json.loads(normalized.strip())
        except json.JSONDecodeError:
            pass

        # Try finding JSON object in the response
        try:
            start = cleaned_text.index('{')
            end = cleaned_text.rindex('}') + 1
            snippet = cleaned_text[start:end]
            snippet = re.sub(r',\s*([}\]])', r'\1', snippet)
            return json.loads(snippet)
        except (ValueError, json.JSONDecodeError):
            pass

        print(f"⚠ Failed to parse OpenRouter JSON response: {cleaned_text[:500]}")
        return None

    def parse_cv_with_ai(self, raw_text):
        """
        Use AI to extract all structured data from CV text.
        Replaces regex/NLTK/taxonomy-based parsing entirely.
        Returns structured parsed data similar to CVParserService.parse_cv() output.
        """
        prompt = f"""Analyze the following CV/Resume text and extract structured information.

IMPORTANT: Respond ONLY with valid JSON. No markdown, no code blocks, no extra text.

CV TEXT:
---
{raw_text[:10000]}
---

Extract and return a JSON object with EXACTLY this structure:
{{
    "extracted_skills": [
        {{
            "skill_name": "<skill name>",
            "category": "<one of: Programming Languages, Web Technologies, Backend Frameworks, Databases, Cloud & DevOps, Data Science & ML, Mobile Development, Version Control & Tools, Testing, Methodologies & Concepts, Technical Skills>",
            "subcategory": "Technical",
            "confidence_score": <float 0.0-1.0 based on how clearly mentioned>,
            "match_count": <int, estimated mentions>,
            "weight": <float 0.5-1.0 based on importance>
        }}
    ],
    "experience_years": <number or 0 if not found>,
    "education_level": "<one of: PhD, Masters, Bachelors, Diploma, High School, Not Specified>",
    "certifications": ["<certification 1>", "<certification 2>"],
    "projects": ["<brief project description 1>", "<brief project description 2>"],
    "tools_technologies": ["<tool 1>", "<tool 2>"]
}}

Rules:
- Extract ALL technical skills mentioned (programming languages, frameworks, databases, tools, cloud services, methodologies etc.)
- Be thorough - include every skill you can identify from the text
- Set confidence_score higher (0.8-1.0) for skills with clear context/evidence, lower (0.5-0.7) for briefly mentioned ones
- For experience_years, extract the total years of professional experience
- For education, identify the highest level achieved
- Extract real certifications mentioned (AWS, Google, Microsoft, etc.)
- Extract project names/descriptions mentioned
- List all tools and technologies mentioned"""

        try:
            response_text = self._call_openrouter(prompt)
            parsed = self._parse_json_response(response_text)

            if parsed and "extracted_skills" in parsed:
                print("✓ OpenRouter AI CV parsing completed successfully")
                return {
                    "success": True,
                    "extracted_skills": parsed.get("extracted_skills", []),
                    "experience_years": parsed.get("experience_years", 0),
                    "education_level": parsed.get("education_level", "Not Specified"),
                    "certifications": parsed.get("certifications", []),
                    "projects": parsed.get("projects", [])[:10],
                    "tools_technologies": parsed.get("tools_technologies", []),
                    "skill_count": len(parsed.get("extracted_skills", [])),
                    "text_length": len(raw_text)
                }
            else:
                print("⚠ OpenRouter returned unparseable response for CV parsing")
                return {"success": False, "error": "AI returned invalid response"}

        except Exception as e:
            print(f"⚠ OpenRouter CV parsing failed: {str(e)}")
            return {"success": False, "error": str(e)}

    def analyze_cv(self, raw_text):
        """
        AI-powered CV quality analysis and verification.
        Replaces GeminiCVService.analyze_cv().
        Returns structured analysis with quality score, summary, skills, etc.
        """
        prompt = f"""You are an expert CV/Resume analyst and career advisor. Analyze the following CV text and provide a comprehensive verification report.

IMPORTANT: Respond ONLY with valid JSON, no markdown formatting, no code blocks, no extra text.

CV TEXT:
---
{raw_text[:8000]}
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

        try:
            response_text = self._call_openrouter(prompt)
            analysis = self._parse_json_response(response_text)

            if analysis:
                analysis["ai_available"] = True
                print("✓ OpenRouter AI CV analysis completed successfully")
                return analysis
            else:
                print("⚠ OpenRouter returned unparseable analysis response, using fallback")
                return self._fallback_analysis()

        except Exception as e:
            print(f"⚠ OpenRouter AI analysis failed: {str(e)}")
            return self._fallback_analysis()

    def _fallback_analysis(self):
        """Return a fallback response when OpenRouter is unavailable"""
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
