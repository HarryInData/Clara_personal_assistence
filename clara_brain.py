import os
import sys
import json
import time
import threading
import tempfile
import google.generativeai as genai
import speech_recognition as sr
import pyttsx3
from dotenv import load_dotenv

# --- ROBUST CONFIGURATION & ENV LOADING ---
# Load default .env, fallback to api.env where user key is stored
load_dotenv()
if not os.getenv("GOOGLE_API_KEY") and os.path.exists("api.env"):
    load_dotenv("api.env")

# --- CONSOLE STYLING (ANSI Escape Codes) ---
if os.name == 'nt':
    os.system('color')  # Enable ANSI color processing in Windows Console

class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

BANNER = f"""
{Colors.CYAN}{Colors.BOLD}
  _____ _        _    ____      _   
 / ___/| |      / \\  |  _ \\  / \\  
| |    | |     /___\\ | |_) |/ _  \\ 
| |___ | |___ / ___ \\|  _ < / ___ \\
 \\____/|____/ /     \\_\\_| \\_/_/   \\_\\
{Colors.ENDC}
{Colors.BLUE}   ✨ Your Algo-Athletes AI Bestie ✨{Colors.ENDC}
"""

def type_text(text, speed=0.015):
    """Prints text character by character for a premium conversational feel."""
    for char in text:
        sys.stdout.write(char)
        sys.stdout.flush()
        time.sleep(speed)
    print()

# --- MULTI-THREADED THINKING SPINNER ---
class Spinner:
    def __init__(self, message="Clara is thinking..."):
        self.message = message
        self.running = False
        self._thread = None

    def _spin(self):
        spinner_chars = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
        idx = 0
        while self.running:
            sys.stdout.write(f"\r{Colors.YELLOW}{spinner_chars[idx]} {self.message}{Colors.ENDC}")
            sys.stdout.flush()
            idx = (idx + 1) % len(spinner_chars)
            time.sleep(0.1)
        # Clear spinner line on exit
        sys.stdout.write("\r" + " " * (len(self.message) + 4) + "\r")
        sys.stdout.flush()

    def start(self):
        self.running = True
        self._thread = threading.Thread(target=self._spin)
        self._thread.daemon = True
        self._thread.start()

    def stop(self):
        self.running = False
        if self._thread:
            self._thread.join()

# --- CLARA'S MEMORY SYSTEM ---
MEMORY_FILE = "clara_memory.json"

def is_valid_memory(history):
    """Return whether persisted history matches Clara's expected chat schema."""
    if not isinstance(history, list):
        return False

    for message in history:
        if not isinstance(message, dict):
            return False
        if message.get("role") not in {"user", "model"}:
            return False

        parts = message.get("parts")
        if not isinstance(parts, list) or not parts:
            return False
        if not all(isinstance(part, str) for part in parts):
            return False

    return True


def load_memory():
    if os.path.exists(MEMORY_FILE):
        try:
            with open(MEMORY_FILE, "r", encoding="utf-8") as f:
                content = f.read().strip()
                if not content:
                    return []

                history = json.loads(content)
                if not is_valid_memory(history):
                    print(f"{Colors.YELLOW}[Memory Warning: Invalid history format. Starting fresh]{Colors.ENDC}")
                    return []
                return history
        except (OSError, json.JSONDecodeError) as e:
            print(f"{Colors.YELLOW}[Memory Warning: Failed to load history ({e}). Starting fresh]{Colors.ENDC}")
            return []
    return []

def save_memory(history_objects):
    serializable_history = []
    for message in history_objects:
        serializable_history.append({
            "role": message.role,
            "parts": [part.text for part in message.parts]
        })

    temp_path = None
    try:
        memory_dir = os.path.dirname(os.path.abspath(MEMORY_FILE))
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=memory_dir,
            prefix=".clara_memory.",
            suffix=".tmp",
            delete=False,
        ) as temp_file:
            temp_path = temp_file.name
            json.dump(serializable_history, temp_file, indent=4)

        # Replacing within the same directory keeps the write atomic.
        os.replace(temp_path, MEMORY_FILE)
        temp_path = None
    except Exception as e:
        print(f"\n{Colors.RED}[Error saving memory: {e}]{Colors.ENDC}")
    finally:
        if temp_path and os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except OSError:
                pass

# --- GLOBAL INITIALIZATIONS ---
# Initialize TTS once globally for resource efficiency
tts_engine = None
try:
    tts_engine = pyttsx3.init()
    tts_engine.setProperty('rate', 180)
    voices = tts_engine.getProperty('voices')
    if len(voices) > 0:
        tts_engine.setProperty('voice', voices[0].id)
except Exception as e:
    print(f"{Colors.YELLOW}[TTS Warning: Voice response disabled ({e})]{Colors.ENDC}")

def speak(text):
    if tts_engine:
        try:
            tts_engine.say(text)
            tts_engine.runAndWait()
        except Exception as e:
            print(f"\n{Colors.RED}[TTS Error: {e}]{Colors.ENDC}")

# Initialize speech recognizer once globally
recognizer = sr.Recognizer()
mic_is_calibrated = False

def calibrate_microphone():
    global mic_is_calibrated
    if mic_is_calibrated:
        return
    print(f"{Colors.BLUE}[Calibrating microphone for ambient background noise...]{Colors.ENDC}")
    try:
        with sr.Microphone() as source:
            recognizer.adjust_for_ambient_noise(source, duration=1.2)
        mic_is_calibrated = True
        print(f"{Colors.GREEN}[Microphone calibrated successfully!]{Colors.ENDC}")
    except Exception as e:
        print(f"{Colors.YELLOW}[Calibration warning: {e}. Continuing with defaults.]{Colors.ENDC}")

def listen():
    if not mic_is_calibrated:
        calibrate_microphone()
        
    try:
        with sr.Microphone() as source:
            recognizer.pause_threshold = 0.8
            print(f"\n{Colors.CYAN}[Clara is listening...]{Colors.ENDC}")
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=8)
            
            # Print a transcribing status line
            sys.stdout.write(f"{Colors.YELLOW}Transcribing voice...{Colors.ENDC}")
            sys.stdout.flush()
            
            query = recognizer.recognize_google(audio, language='en-in')
            
            # Clear transcribing line
            sys.stdout.write("\r" + " " * 25 + "\r")
            sys.stdout.flush()
            
            print(f"{Colors.GREEN}{Colors.BOLD}Me:{Colors.ENDC} {query}")
            return query
    except sr.WaitTimeoutError:
        # Silent timeouts (user didn't say anything) are handled gracefully
        return None
    except sr.UnknownValueError:
        # Speech heard but unrecognized
        return None
    except Exception as e:
        # Any other mic or networking issues
        return None

# --- MAIN SETUP ---
api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    print(f"{Colors.RED}{Colors.BOLD}[ERROR] GOOGLE_API_KEY environment variable not set!{Colors.ENDC}")
    print(f"{Colors.YELLOW}Please ensure a valid key is set in api.env or .env file.{Colors.ENDC}")
    sys.exit(1)

genai.configure(api_key=api_key)

# Dynamic Model Selection with stable fallbacks prioritizing active Flash models
model_name = "gemini-2.5-flash"  # default standard fallback
try:
    available_models = [m.name for m in genai.list_models() if 'generateContent' in m.supported_generation_methods]
    
    # Preferred order of Flash models (to avoid rate limits / quota issues on Pro models)
    flash_preferences = [
        "gemini-2.5-flash",
        "gemini-2.0-flash",
        "gemini-1.5-flash",
        "gemini-3.5-flash",
        "gemini-flash-latest"
    ]
    
    matched_model = None
    for pref in flash_preferences:
        matched_model = next((m for m in available_models if pref in m), None)
        if matched_model:
            model_name = matched_model
            break
            
    if not model_name:
        # Fallback to any general flash model that isn't a text-to-speech or image variant
        model_name = next((m for m in available_models if "flash" in m and "preview" not in m), None)
        
    if not model_name:
        # Final fallback to standard gemini-pro or first available
        model_name = next((m for m in available_models if "gemini-pro" in m), "gemini-pro")
except Exception:
    # Skip model scan on API errors / lack of connection, use default name
    pass

model = genai.GenerativeModel(model_name)

# Start/Resume Chat
history = load_memory()
if not history:
    history = [
        {"role": "user", "parts": ["You are Clara. You are my best friend and a brilliant AI. You know I'm a BCA student at CCSU, I run the Algo-Athletes group, and I am working on upskilling my Data analysis and communication skills. Always be supportive and witty."]},
        {"role": "model", "parts": ["Got it! I'm Clara, your AI bestie. Let's crush those CCSU exams and make Algo-Athletes legendary. How can I help you today?"]}
    ]

chat = model.start_chat(history=history)

# --- MAIN ENGINE ---
print(BANNER)
welcome_msg = "Hey! Clara here. Ready to crush it?" if len(history) <= 2 else "Hey! Welcome back. How is your upskilling going?"
print(f"{Colors.BLUE}{Colors.BOLD}Clara:{Colors.ENDC} {welcome_msg}")
speak(welcome_msg)

try:
    while True:
        user_input = listen()
        
        if user_input:
            # Check exit commands
            if "exit" in user_input.lower() or "bye" in user_input.lower():
                farewell = "Catch you later! Don't forget to check the Algo-Athletes group."
                print(f"{Colors.BLUE}{Colors.BOLD}Clara:{Colors.ENDC} {farewell}")
                speak(farewell)
                save_memory(chat.history) 
                break
                
            # Use threading spinner while waiting for Gemini API response
            spinner = Spinner("Clara is thinking...")
            spinner.start()
            try:
                response = chat.send_message(user_input)
                spinner.stop()
                
                # Cleanup formatting for clean TTS speech
                clean_text = response.text.replace('*', '')
                
                print(f"{Colors.BLUE}{Colors.BOLD}Clara:{Colors.ENDC} ", end="")
                type_text(clean_text)
                
                # Progressively save conversation history
                save_memory(chat.history)
                
                speak(clean_text)
            except Exception as e:
                spinner.stop()
                error_msg = "I'm having a bit of a brain freeze. Can you say that again?"
                print(f"{Colors.BLUE}{Colors.BOLD}Clara:{Colors.ENDC} {error_msg} (Error: {e})")
                speak(error_msg)

except KeyboardInterrupt:
    save_memory(chat.history)
    print(f"\n{Colors.GREEN}Session Saved. Goodbye!{Colors.ENDC}")