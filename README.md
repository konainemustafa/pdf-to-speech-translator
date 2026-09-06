# 🎙️ BookVoice — Text-to-Speech Studio

A desktop application that converts text and PDF files into natural-sounding speech, with built-in multi-language translation and MP3 export — all wrapped in a sleek black-and-gold Tkinter interface.

## ✨ Features
- **Text & PDF input** — paste text directly, open a file, or drag-and-drop `.txt`/`.pdf` files
- **Text-to-speech playback** with adjustable rate and volume, and live word-by-word highlighting as it reads
- **Multi-language translation** — translate loaded text into 20+ languages before reading it aloud
- **MP3 export** — save the spoken text as an audio file in any supported language
- **Custom voice selection** from all voices installed on your system
- Clean, modern dark-themed UI with a gold accent color scheme

## 🛠️ Tech Stack

- **Python 3** + **Tkinter** (GUI)
- **pyttsx3** — offline text-to-speech engine
- **gTTS** — Google Text-to-Speech, used for MP3 export
- **PyPDF2** — PDF text extraction
- **deep-translator** — Google Translate integration
- **tkinterdnd2** *(optional)* — drag-and-drop file support

## 📦 Installation

```bash
git clone https://github.com/konainemustafa/pdf-to-speech-translator.git
cd pdf-to-speech-translator
pip install pyttsx3 gTTS PyPDF2 deep-translator tkinterdnd2
python bookvoice.py
```

> **Note:** Translation and MP3 export require an internet connection. Offline playback (Start/Stop) works without one.

## 🚀 Usage

1. Launch the app — paste text directly, or drag & drop / browse for a `.txt` or `.pdf` file
2. Choose a voice, language, speed, and volume from the controls
3. Click **Start** to hear it read aloud, or **Translate & Read** to translate first
4. Click **Save MP3** to export the current text as an audio file

## 📋 Requirements

- Python 3.8+
- Internet connection (for translation and MP3 export only)

## 📄 License

This project is open source and available for personal and educational use.