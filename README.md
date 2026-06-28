# Clara - Dynamic AI Voice Assistant & Bestie 🎙️✨

[![Python Version](https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12-blue)](https://www.python.org/)
[![Model](https://img.shields.io/badge/Model-Gemini%202.5%20Flash-orange)](https://deepmind.google/technologies/gemini/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**Clara** is a highly efficient, low-latency terminal voice assistant and personal companion. Powered by Google's Gemini models and configured specifically for BCA students, it acts as a supportive friend, a wit-filled tutor, and an upskilling guide.

Clara features local chat memory, ultra-fast voice capture, offline text-to-speech output, and a premium command-line interface with colorized status messages and dynamic animations.

---

## 🌟 Key Features

*   **⚡ Sub-Second Input Latency**: Microphone noise calibration is done exactly once at startup. You can speak continuously without the standard 1–2 second delays between sentences.
*   **🗣️ Offline High-Efficiency TTS**: Employs Windows native `pyttsx3` (Microsoft David SAPI5 engine) for high-performance offline speech generation, preventing latency from cloud-based voices.
*   **🧠 Local Conversation Memory**: Progressively logs conversation states in a structured `clara_memory.json` after every turn, protecting against session crashes.
*   **⚙️ Intelligent Free-Tier Model Selection**: Scans your Google Generative AI account to auto-select active Flash models (such as `gemini-2.5-flash`), automatically bypassing limited Pro/Preview models that cause `Quota Exceeded` failures on free keys.
*   **🎨 Premium CLI Aesthetics**: Uses custom ANSI styling, typing animations, a startup banner, and a multi-threaded thinking spinner (`⠋ Clara is thinking...`) to provide premium visual feedback.

---

## 🛠️ Installation & Setup

### Prerequisites
Make sure you have **Python 3.10+** installed.

### 1. Clone the Repository
```bash
git clone https://github.com/HarryInData/Clara_personal_assistence.git
cd Clara_personal_assistence
```

### 2. Create and Activate a Virtual Environment
```bash
# On Windows
python -m venv .venv
.venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

> [!NOTE]
> If you encounter issues installing `PyAudio` on Windows, you can install it using pre-compiled wheels:
> `pip install pipwin` followed by `pipwin install pyaudio`, or download the wheel directly from PyPI.

### 4. Configure Your API Key (Crucial!)
Create a file named `api.env` or `.env` in the root directory and add your Google API key:
```env
GOOGLE_API_KEY="your_actual_gemini_api_key_here"
```
*(Note: Both `.gitignore` and `api.env` are set to prevent committing your API key to public repositories.)*

---

## 🚀 How to Run

Simply launch the script using the python virtual environment:
```bash
python clara_brain.py
```

### Conversing with Clara:
*   Once the microphone calibrates (takes about 1 second), Clara will speak and wait for you.
*   Speak naturally into your microphone.
*   Say **"Exit"** or **"Bye"** to gracefully close Clara and save the conversation memory.

---

## 📂 Project Structure

```text
├── clara_brain.py        # Core application engine, speech recognizer & TTS loop
├── requirements.txt      # Python dependencies list
├── .gitignore            # Excludes keys, virtual environments, and local memory
├── api.env               # Local storage for Google API key (created by user)
└── clara_memory.json     # Saved dialogue memory (automatically created at runtime)
```

---

## 🛡️ License
Distributed under the MIT License. See `LICENSE` for more information.

---

*Made with 💖 for CCSU Algo-Athletes.*
