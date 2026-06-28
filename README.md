# AgenticAI Tutor

AgenticAI Tutor is an interactive AI-powered learning companion built with Streamlit. It helps students explore topics, generate quizzes, receive AI explanations, and track progress in a simple and engaging experience.

## Features

- Topic-based learning with AI-generated explanations
- Interactive multiple-choice quizzes
- Audio explanations using text-to-speech
- Multilingual content support
- Progress tracking and performance insights
- Student login and registration flow

## Tech Stack

![Python](https://img.shields.io/badge/Python-3.11-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-1.x-FF4B4B)
![Requests](https://img.shields.io/badge/Requests-HTTP-orange)
![Deep Translator](https://img.shields.io/badge/DeepTranslator-Enabled-green)

## Folder Structure

```text
AgenticAI-Tutor-main/
├── app/
│   ├── aap.py
│   ├── api_utils.py
│   ├── content_engine.py
│   ├── dashboard.py
│   ├── login.py
│   ├── main_ui.py
│   ├── quiz_generator.py
│   ├── tracker.py
│   ├── translator.py
│   ├── users.json
│   └── voice_io.py
├── data/
│   └── progress_log.json
├── .github/
├── .editorconfig
├── .gitattributes
├── .gitignore
├── CHANGELOG.md
├── CODE_OF_CONDUCT.md
├── CONTRIBUTING.md
├── LICENSE
├── README.md
├── SECURITY.md
├── example.env
├── requirements.txt
└── test.py
```

## Installation

1. Clone the repository:

```bash
git clone https://github.com/Devil-54/AgenticAI-Tutor.git
cd AgenticAI-Tutor
```

2. Create and activate a virtual environment:

```bash
python -m venv .venv
.venv\Scripts\activate
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Create a local environment file:

```bash
copy example.env .env
```

## Environment Variables

Add the following values to your .env file:

```env
OPENROUTER_API_KEY=
OPENROUTER_MODEL=deepseek/deepseek-chat
OPENROUTER_URL=https://openrouter.ai/api/v1/chat/completions
```

## Running the Project

### Development

```bash
cd app
streamlit run aap.py
```

### Production

Use a hosting platform such as Streamlit Cloud, Render, or Railway with the same command above.

## API Documentation

The application currently uses the OpenRouter API for:

- Topic explanation generation
- Quiz generation
- AI-based answer explanations

## Future Improvements

- Add a proper backend and database
- Introduce user profiles and authentication persistence
- Add lesson recommendations based on performance
- Expand language support and accessibility features

## Contributing

Contributions are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request.

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.

## Author

GitHub: https://github.com/Devil-54
