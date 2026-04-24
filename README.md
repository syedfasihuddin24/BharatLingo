# 🇮🇳 BharatLingo — Indian Languages Translator

BharatLingo is a modern, fast, and highly accurate English to Indian Languages translation web application. Built with a **FastAPI** backend and powered by **Helsinki-NLP / MarianMT** deep learning models, it provides instant translations across 7 prominent Indian languages with full phonetic (IAST) transliteration support.

---

## ✨ Features

- **7 Supported Languages**: Hindi, Bengali, Tamil, Telugu, Marathi, Gujarati, and Kannada.
- **High-Accuracy Transliteration**: Built-in accurate Roman/Latin transliteration complying with ISO 15919 / IAST standards for all supported Indic scripts.
- **Premium UI/UX**: World-class design featuring modern glassmorphism, floating gradient orbs, frosted glass cards, and a dark/light theme toggle.
- **Fast & Asynchronous**: Backend powered by FastAPI. Translation tasks are offloaded to an async thread pool with LRU caching, ensuring zero blocking and instant responses for repeated phrases.
- **Quality of Life**: 
  - Clipboard tracking (`Copy` button with visual toasts)
  - Character counter limits
  - Recent translation history preservation
  - Keyboard shortcuts (`Ctrl + Enter` to translate instantly)

## 🛠️ Technology Stack

- **Backend:** Python + [FastAPI](https://fastapi.tiangolo.com/) + Uvicorn
- **Translation Engine:** `deep-translator` (wrapping Google/MarianMT endpoints)
- **Transliteration:** Custom built-in IAST engine with full consonant/matra rules
- **Frontend:** Vanilla HTML5 / CSS3 / JavaScript (Jinja2 templates)

---

## 🚀 How to Run Locally

### 1. Prerequisites
Ensure you have **Python 3.9+** installed on your system.

### 2. Clone and Setup Environment
Navigate into the directory and create a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows use: venv\Scripts\activate
```

### 3. Install Dependencies
Install all required backend packages:
```bash
pip install -r requirements.txt
```

### 4. Run the Development Server
Start the Uvicorn server:
```bash
PYTHONPATH=. uvicorn app.main:app --reload
```

### 5. Access the App
Open your browser and navigate to:  
👉 **http://127.0.0.1:8000**

---

## 📂 Project Structure

```text
en-hi-translator/
├── app/
│   ├── api/
│   │   └── routes.py         # FastAPI translation routes
│   ├── core/
│   │   └── config.py         # Environment configurations
│   ├── services/
│   │   └── translator.py     # Caching, Transliteration, & Translation logic
│   └── main.py               # Application entry point
├── frontend/
│   └── templates/
│       └── index.html        # Glassmorphism UI & Frontend logic
├── requirements.txt          # Python dependencies
└── README.md                 # Project documentation
```

## 🤝 Contributing
Feel free to open issues or submit pull requests. Adding more languages, refining the transliteration engine, and improving MT quality are highly encouraged!

---

*BharatLingo v2.0*
