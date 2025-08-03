import speech_recognition as sr
from gtts import gTTS
import fitz  # PyMuPDF
import difflib
import os
import re
import string

language_codes = {
    'english': 'en',
    'hindi': 'hi',
    'tamil': 'ta',
    'telugu': 'te',
    'bengali': 'bn'
}

def voice_to_text(lang_code='en'):
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        print("\n🎤 Speak now...")
        audio = recognizer.listen(source)
    try:
        text = recognizer.recognize_google(audio, language=lang_code)
        print(f"📝 Recognized Text: {text}")
        return text
    except sr.UnknownValueError:
        print("❌ Could not understand audio.")
        return None
    except sr.RequestError:
        print("❌ Could not request results; check your network.")
        return None

def text_to_voice(text, lang_code='en'):
    tts = gTTS(text=text, lang=lang_code)
    output_path = "output_audio.mp3"
    tts.save(output_path)
    print(f"🔊 Playing Answer...")
    os.system(f"start {output_path}" if os.name == "nt" else f"mpg123 {output_path}")

def preprocess_string(s):
    # Lowercase, remove punctuation, strip whitespace
    s = s.lower()
    s = re.sub(f"[{re.escape(string.punctuation)}]", "", s)
    s = s.replace("-", " ")
    s = re.sub(r"\b(scheme|initiative|mission|yojana|programme|program|act)\b", "", s)
    s = re.sub(r"\s+", " ", s)
    return s.strip()

def extract_scheme_sections(pdf_path):
    doc = fitz.open(pdf_path)

    full_text = ""
    for page in doc:
        full_text += page.get_text()

    # Flexible regex: matches "1. Title\nContent" up to next number-dot-space or end
    pattern = r"(\d+)\.\s+([^\n]+)\n(.+?)(?=\n\d+\.\s|$)"
    matches = re.findall(pattern, full_text, flags=re.DOTALL)

    schemes = {}
    for num, title, content in matches:
        cleaned_title = preprocess_string(title)
        schemes[cleaned_title] = content.strip()

    # Debug: print extracted titles
    print("\nExtracted scheme titles:")
    for t in schemes.keys():
        print(f"- {t}")
    return schemes

def search_best_scheme(user_query, schemes):
    cleaned_query = preprocess_string(user_query)
    best_title = ""
    best_score = 0.0

    for title in schemes.keys():
        score = difflib.SequenceMatcher(None, cleaned_query, title).ratio()
        if score > best_score:
            best_score = score
            best_title = title

    print(f"🔍 Best Match Title: {best_title} (Score: {best_score:.2f})")
    if best_score > 0.5:  # 50% threshold for better accuracy
        return schemes[best_title]
    else:
        return "Sorry, no relevant scheme found."

def main():
    print("\n📚 Supported Languages:")
    for idx, lang in enumerate(language_codes.keys(), start=1):
        print(f"{idx}. {lang.capitalize()}")

    try:
        choice = int(input("\nEnter your language choice (number): ")) - 1
        selected_lang = list(language_codes.values())[choice]
    except Exception as e:
        print("❌ Invalid choice. Defaulting to English.")
        selected_lang = "en"

    text = voice_to_text(lang_code=selected_lang)
    if text:
        schemes = extract_scheme_sections("JansahayakAIdataset.pdf")
        answer = search_best_scheme(text, schemes)
        print(f"\n✅ Answer Found:\n{answer}\n")
        text_to_voice(answer, lang_code=selected_lang)

if __name__ == "__main__":
    main()
