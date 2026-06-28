import requests
import json
from config import OPENROUTER_API_KEY, OPENROUTER_MODEL, OPENROUTER_URL

# ------------------ QUIZ GENERATOR ------------------
def generate_quiz(topic, level="medium", num_questions=5):
    prompt = f"""
Return ONLY valid JSON.

{{
  "quiz": [
    {{
      "question": "string",
      "options": ["string","string","string","string"],
      "correct_index": 0
    }}
  ]
}}

Make {num_questions} MCQs on "{topic}" at {level} difficulty.
"""

    if not OPENROUTER_API_KEY:
        return {"error": "Missing OPENROUTER_API_KEY. Please set it in your environment or .env file."}

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://localhost",
        "X-Title": "Agentic AI Tutor"
    }

    payload = {
        "model": OPENROUTER_MODEL,
        "messages": [
            {"role": "system", "content": "You are an AI that creates quizzes for school students."},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0
    }

    try:
        response = requests.post(OPENROUTER_URL, headers=headers, json=payload, timeout=30)

        if response.status_code != 200:
            return {"error": f"HTTP {response.status_code}: {response.text}"}

        if not response.text.strip():
            return {"error": "Empty response from OpenRouter"}

        data = response.json()
        content = data.get("choices", [{}])[0].get("message", {}).get("content", "")

        if not content:
            return {"error": "No content returned from model"}

        # ------------------ REMOVE CODE FENCES ------------------
        content = content.strip()

        # remove ```json or ``` at start
        if content.lower().startswith("```json"):
            content = content[7:].strip()
        elif content.startswith("```"):
            content = content[3:].strip()

        # remove ``` at end if present
        if content.endswith("```"):
            content = content[:-3].strip()

        # ------------------ SAFE JSON PARSE ------------------
        try:
            quiz_data = json.loads(content)
            return quiz_data
        except json.JSONDecodeError as e:
            return {"error": f"JSON parse error: {str(e)} | Response: {content[:500]}"}

    except Exception as e:
        return {"error": str(e)}

# ------------------ PARSE QUIZ ------------------
def parse_quiz(data):
    """
    Converts quiz JSON into UI-friendly format
    """
    questions = []

    if not isinstance(data, dict):
        return questions

    for q in data.get("quiz", []):
        questions.append({
            "question": q["question"],
            "options": q["options"],
            "correct_index": q["correct_index"],
            "answer": q["options"][q["correct_index"]]
        })

    return questions
