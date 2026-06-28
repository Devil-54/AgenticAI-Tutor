import requests
from config import OPENROUTER_API_KEY, OPENROUTER_MODEL, OPENROUTER_URL


def get_topic_content(subject, topic, grade_level):
    prompt = (
        f"Explain the topic '{topic}' under subject '{subject}' "
        f"to a student in class {grade_level} in simple terms with examples."
    )

    if not OPENROUTER_API_KEY:
        return "❌ Missing OPENROUTER_API_KEY. Please set it in your environment or .env file."

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://localhost",
        "X-Title": "Agentic AI Tutor"
    }

    payload = {
        "model": OPENROUTER_MODEL,
        "messages": [
            {"role": "system", "content": "You are a helpful AI tutor that simplifies concepts for school students."},
            {"role": "user", "content": prompt}
        ]
    }

    try:
        response = requests.post(OPENROUTER_URL, headers=headers, json=payload, timeout=30)

        if response.status_code != 200:
            return f"❌ Error: {response.text}"

        data = response.json()
        return data["choices"][0]["message"]["content"]

    except Exception as e:
        return f"❌ Error: {str(e)}"
