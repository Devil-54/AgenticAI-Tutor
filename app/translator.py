from deep_translator import GoogleTranslator

def translate_content(text, lang_code):
    try:
        translated_text = GoogleTranslator(
            source='auto',
            target=lang_code
        ).translate(text)
        return translated_text
    except Exception as e:
        return f"Translation Error: {str(e)}"
