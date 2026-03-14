"""
AI Interview Agent Service
Provides live interview session orchestration with dynamic follow-ups and scoring.
"""

import uuid
from datetime import datetime
import requests
from services.openrouter_cv_service import OpenRouterCVService


class InterviewAgentService:
    """Live interview orchestration service."""

    _sessions = {}

    def __init__(self, deepgram_api_key=''):
        self.ai = OpenRouterCVService()
        self.deepgram_api_key = (deepgram_api_key or '').strip()

    def start_session(self, role, level='Mid-Level', job_description='', candidate_name='Candidate', max_questions=6):
        """Start a new interview session and return first question."""
        role = (role or '').strip()
        if not role:
            return {'success': False, 'error': 'Role is required'}

        max_questions = max(3, min(10, int(max_questions or 6)))

        plan = self._generate_question_plan(role, level, job_description, max_questions)
        if not plan.get('success'):
            return plan

        session_id = uuid.uuid4().hex
        session_data = {
            'session_id': session_id,
            'created_at': datetime.utcnow().isoformat(),
            'role': role,
            'level': level,
            'job_description': job_description,
            'candidate_name': candidate_name,
            'max_questions': max_questions,
            'questions': plan['questions'],
            'rubric': plan.get('rubric', []),
            'current_index': 0,
            'current_question': plan['questions'][0] if plan['questions'] else 'Tell me about yourself.',
            'turns': [],
            'completed': False
        }

        self._sessions[session_id] = session_data

        return {
            'success': True,
            'session_id': session_id,
            'opening': plan.get('opening', 'Welcome to your interview simulation.'),
            'current_question': session_data['current_question'],
            'remaining_questions': len(plan['questions'])
        }

    def submit_answer(self, session_id, answer):
        """Evaluate answer, ask dynamic follow-up, and continue interview."""
        answer = (answer or '').strip()
        if not answer:
            return {'success': False, 'error': 'Answer is required'}

        session_data = self._sessions.get(session_id)
        if not session_data:
            return {'success': False, 'error': 'Session not found'}

        if session_data.get('completed'):
            return {'success': False, 'error': 'Session is already completed'}

        current_question = session_data.get('current_question') or 'Please continue.'
        evaluation = self._evaluate_answer(
            role=session_data['role'],
            level=session_data['level'],
            question=current_question,
            answer=answer,
            transcript=self._build_transcript(session_data)
        )

        turn = {
            'question': current_question,
            'answer': answer,
            'evaluation': evaluation,
            'timestamp': datetime.utcnow().isoformat()
        }
        session_data['turns'].append(turn)

        # Dynamic follow-up once per core question, if suggested.
        follow_up = (evaluation.get('follow_up_question') or '').strip()
        should_follow = bool(evaluation.get('should_follow_up', False)) and bool(follow_up)

        if should_follow and not session_data.get('follow_up_pending'):
            session_data['follow_up_pending'] = True
            session_data['current_question'] = follow_up
            return {
                'success': True,
                'evaluation': evaluation,
                'next_question': follow_up,
                'is_follow_up': True,
                'is_complete': False
            }

        # Move to next core question
        session_data['follow_up_pending'] = False
        session_data['current_index'] += 1

        if session_data['current_index'] >= len(session_data['questions']):
            session_data['completed'] = True
            return {
                'success': True,
                'evaluation': evaluation,
                'next_question': None,
                'is_follow_up': False,
                'is_complete': True
            }

        next_question = session_data['questions'][session_data['current_index']]
        session_data['current_question'] = next_question

        return {
            'success': True,
            'evaluation': evaluation,
            'next_question': next_question,
            'is_follow_up': False,
            'is_complete': False
        }

    def finish_session(self, session_id):
        """Finalize interview and generate report."""
        session_data = self._sessions.get(session_id)
        if not session_data:
            return {'success': False, 'error': 'Session not found'}

        session_data['completed'] = True
        report = self._generate_report(session_data)

        return {
            'success': True,
            'report': report,
            'transcript': self._build_transcript(session_data),
            'turns': session_data['turns']
        }

    def interact(self, session_id, message):
        """Respond conversationally as the interviewer during live session."""
        message = (message or '').strip()
        if not message:
            return {'success': False, 'error': 'Message is required'}

        session_data = self._sessions.get(session_id)
        if not session_data:
            return {'success': False, 'error': 'Session not found'}

        transcript = self._build_transcript(session_data)
        current_question = session_data.get('current_question') or ''

        prompt = f"""You are a professional interviewer in a live interview simulation.

Role: {session_data.get('role', '')}
Level: {session_data.get('level', '')}
Candidate Name: {session_data.get('candidate_name', 'Candidate')}
Current Interview Question: {current_question}
Interview Transcript So Far:
{transcript[-3500:]}

Candidate Message:
{message}

Behavior rules:
- Sound like a real interviewer: concise, warm, and professional.
- If candidate asks for clarification, rephrase current question simply.
- If candidate asks for a hint, provide one high-level hint without giving full answer.
- If candidate asks non-interview logistics (time, format), answer briefly and bring focus back.
- Encourage candidate to continue answering the current question.
- Keep response under 90 words.

Return ONLY valid JSON with this exact structure:
{{
  "reply": "<interviewer response>",
  "intent": "<clarify|hint|logistics|motivate|other>",
  "should_continue_current_question": <true|false>
}}
"""

        try:
            raw = self.ai._call_openrouter(prompt, max_tokens=500)
            parsed = self.ai._parse_json_response(raw)
            if isinstance(parsed, dict):
                reply = str(parsed.get('reply', '')).strip()
                intent = str(parsed.get('intent', 'other')).strip() or 'other'
                should_continue = bool(parsed.get('should_continue_current_question', True))
                if reply:
                    session_data.setdefault('interactions', []).append({
                        'candidate_message': message,
                        'interviewer_reply': reply,
                        'intent': intent,
                        'timestamp': datetime.utcnow().isoformat()
                    })
                    return {
                        'success': True,
                        'reply': reply,
                        'intent': intent,
                        'should_continue_current_question': should_continue,
                        'current_question': current_question
                    }
        except Exception:
            pass

        fallback_reply = 'Good question. Focus on a clear structure: situation, action, and result. Please continue your answer to the current question.'
        session_data.setdefault('interactions', []).append({
            'candidate_message': message,
            'interviewer_reply': fallback_reply,
            'intent': 'other',
            'timestamp': datetime.utcnow().isoformat()
        })
        return {
            'success': True,
            'reply': fallback_reply,
            'intent': 'other',
            'should_continue_current_question': True,
            'current_question': current_question
        }

    def transcribe_audio(self, audio_bytes, mime_type='audio/webm'):
        """Transcribe interview audio with Deepgram."""
        if not self.deepgram_api_key:
            return {'success': False, 'error': 'Deepgram API key is not configured'}

        url = 'https://api.deepgram.com/v1/listen?model=nova-2&smart_format=true&punctuate=true'
        headers = {
            'Authorization': f'Token {self.deepgram_api_key}',
            'Content-Type': mime_type or 'application/octet-stream'
        }

        try:
            response = requests.post(url, headers=headers, data=audio_bytes, timeout=45)
            response.raise_for_status()
            payload = response.json()
            transcript = (
                payload.get('results', {})
                .get('channels', [{}])[0]
                .get('alternatives', [{}])[0]
                .get('transcript', '')
            )
            return {'success': True, 'transcript': transcript, 'raw': payload}
        except Exception as e:
            return {'success': False, 'error': f'Deepgram transcription failed: {str(e)}'}

    def _generate_question_plan(self, role, level, job_description, max_questions):
        prompt = f"""You are an expert interviewer.
Generate a focused interview plan.

Role: {role}
Level: {level}
Job Description: {job_description[:2500]}
Question Count: {max_questions}

Return ONLY valid JSON with this exact structure:
{{
  "opening": "<short welcome line>",
  "questions": ["<q1>", "<q2>", "<q3>"],
  "rubric": [
    {{"dimension": "Technical Depth", "weight": 30}},
    {{"dimension": "Problem Solving", "weight": 25}},
    {{"dimension": "Communication", "weight": 20}},
    {{"dimension": "Practical Experience", "weight": 25}}
  ]
}}

Constraints:
- questions length must be exactly {max_questions}
- include mix of technical + behavioral
- make questions role-specific
"""

        try:
            raw = self.ai._call_openrouter(prompt, max_tokens=1800)
            parsed = self.ai._parse_json_response(raw)
            if isinstance(parsed, dict) and isinstance(parsed.get('questions'), list) and parsed['questions']:
                questions = [str(q).strip() for q in parsed['questions'] if str(q).strip()]
                if len(questions) < max_questions:
                    questions.extend(self._fallback_questions(role, max_questions - len(questions)))
                return {
                    'success': True,
                    'opening': parsed.get('opening', 'Welcome to your interview simulation.'),
                    'questions': questions[:max_questions],
                    'rubric': parsed.get('rubric', [])
                }
        except Exception:
            pass

        return {
            'success': True,
            'opening': 'Welcome. I will ask structured interview questions and adapt based on your answers.',
            'questions': self._fallback_questions(role, max_questions),
            'rubric': [
                {'dimension': 'Technical Depth', 'weight': 30},
                {'dimension': 'Problem Solving', 'weight': 25},
                {'dimension': 'Communication', 'weight': 20},
                {'dimension': 'Practical Experience', 'weight': 25}
            ]
        }

    def _evaluate_answer(self, role, level, question, answer, transcript):
        prompt = f"""You are an interview evaluator.

Role: {role}
Level: {level}
Question: {question}
Candidate Answer: {answer}
Interview So Far: {transcript[-3000:]}

Return ONLY valid JSON with this exact structure:
{{
  "score": <integer 0-10>,
  "feedback": "<brief feedback>",
  "strengths": ["<s1>", "<s2>"],
  "improvements": ["<i1>", "<i2>"],
  "should_follow_up": <true|false>,
  "follow_up_question": "<next probing question or empty string>",
  "competency": "<primary competency being evaluated>"
}}
"""

        try:
            raw = self.ai._call_openrouter(prompt, max_tokens=1200)
            parsed = self.ai._parse_json_response(raw)
            if isinstance(parsed, dict):
                parsed['score'] = int(max(0, min(10, int(parsed.get('score', 0)))))
                parsed['feedback'] = str(parsed.get('feedback', ''))
                parsed['strengths'] = parsed.get('strengths', []) if isinstance(parsed.get('strengths'), list) else []
                parsed['improvements'] = parsed.get('improvements', []) if isinstance(parsed.get('improvements'), list) else []
                parsed['should_follow_up'] = bool(parsed.get('should_follow_up', False))
                parsed['follow_up_question'] = str(parsed.get('follow_up_question', ''))
                parsed['competency'] = str(parsed.get('competency', 'General'))
                return parsed
        except Exception:
            pass

        return {
            'score': 6,
            'feedback': 'Your answer has useful points but can be more structured and specific.',
            'strengths': ['Shows basic understanding'],
            'improvements': ['Add concrete examples', 'Quantify impact where possible'],
            'should_follow_up': False,
            'follow_up_question': '',
            'competency': 'General'
        }

    def _generate_report(self, session_data):
        transcript = self._build_transcript(session_data)
        prompt = f"""You are an interview report generator.

Role: {session_data['role']}
Level: {session_data['level']}
Transcript:
{transcript[-9000:]}

Return ONLY valid JSON with this exact structure:
{{
  "overall_score": <integer 0-100>,
  "hiring_recommendation": "<Strong Hire|Hire|Hold|No Hire>",
  "summary": "<comprehensive summary in 4-6 lines>",
  "category_scores": {{
    "technical": <0-100>,
    "problem_solving": <0-100>,
    "communication": <0-100>,
    "experience": <0-100>
  }},
  "key_strengths": ["<s1>", "<s2>", "<s3>"],
  "improvement_areas": ["<i1>", "<i2>", "<i3>"],
  "next_steps": ["<n1>", "<n2>"]
}}
"""

        try:
            raw = self.ai._call_openrouter(prompt, max_tokens=1700)
            parsed = self.ai._parse_json_response(raw)
            if isinstance(parsed, dict):
                parsed['overall_score'] = int(max(0, min(100, int(parsed.get('overall_score', 0)))))
                return parsed
        except Exception:
            pass

        scores = [int(t.get('evaluation', {}).get('score', 0)) for t in session_data.get('turns', [])]
        avg = int(round((sum(scores) / max(1, len(scores))) * 10))
        return {
            'overall_score': avg,
            'hiring_recommendation': 'Hold' if avg < 70 else 'Hire',
            'summary': 'Interview completed. Candidate showed partial competency across evaluated areas.',
            'category_scores': {
                'technical': avg,
                'problem_solving': max(0, avg - 5),
                'communication': min(100, avg + 3),
                'experience': max(0, avg - 2)
            },
            'key_strengths': ['Completed interview flow', 'Provided responses to core questions'],
            'improvement_areas': ['Add deeper examples', 'Improve answer structure'],
            'next_steps': ['Practice STAR format', 'Do a focused mock on weak areas']
        }

    def _build_transcript(self, session_data):
        lines = []
        for i, turn in enumerate(session_data.get('turns', []), start=1):
            lines.append(f"Q{i}: {turn.get('question', '')}")
            lines.append(f"A{i}: {turn.get('answer', '')}")
        return '\n'.join(lines)

    def _fallback_questions(self, role, count):
        base = [
            f"Walk me through your recent project relevant to {role}.",
            "Describe a technically challenging problem you solved and your approach.",
            "How do you prioritize trade-offs between speed, quality, and scalability?",
            "Tell me about a time you handled disagreement in a team.",
            "How do you debug production issues under time pressure?",
            "What would your 30-60-90 day plan look like for this role?",
            "Explain one core concept in your stack to a non-technical stakeholder."
        ]
        return base[:count]
