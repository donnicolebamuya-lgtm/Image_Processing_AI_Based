import cv2
import google.generativeai as genai
from PIL import Image
import time
import os
from gtts import gTTS
import subprocess
import RPi.GPIO as GPIO
import re

# =========================
# CONFIG
# =========================
API_KEY = "AIzaSyBFarvaLTBGnLqv0ndmcaRlA9HMdtF55C4"
IMAGE_PATH = "captured.jpg"
AUDIO_PATH = "speech.mp3"

BUTTON_PIN = 18
CAM_WIDTH = 640
CAM_HEIGHT = 480
JPEG_QUALITY = 70

# =========================
# SETUP GPIO BUTTON
# =========================
GPIO.setmode(GPIO.BCM)
GPIO.setup(BUTTON_PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)

# =========================
# SETUP GEMINI
# =========================
genai.configure(api_key=API_KEY)
model = genai.GenerativeModel("gemini-2.5-flash")

# =========================
# CLEAN OUTPUT (IMPORTANT)
# =========================
def clean_output(text):
    text = text.strip().lower()
    text = text.split("\n")[0]

    # remove special chars
    text = re.sub(r'[^a-zA-Z0-9 ]', '', text)

    # limit to 4 words
    words = text.split()[:4]

    return " ".join(words) if words else "nothing"

# =========================
# TEXT-TO-SPEECH (gTTS)
# =========================
def speak(text):
    print("\n🔊 Speaking...")

    try:
        if text == "nothing":
            return

        tts = gTTS(text=text, lang='en')
        tts.save(AUDIO_PATH)

        # Play audio using mpg123 (better for Pi)
        subprocess.run(["mpg123", AUDIO_PATH], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        os.remove(AUDIO_PATH)

    except Exception as e:
        print("TTS Error:", e)

# =========================
# CAPTURE IMAGE
# =========================
def capture_image():
    cam = cv2.VideoCapture(0)

    if not cam.isOpened():
        print("❌ Camera error")
        return False

    cam.set(cv2.CAP_PROP_FRAME_WIDTH, CAM_WIDTH)
    cam.set(cv2.CAP_PROP_FRAME_HEIGHT, CAM_HEIGHT)

    time.sleep(1)

    for _ in range(5):
        cam.read()

    ret, frame = cam.read()

    if not ret:
        print("❌ Capture failed")
        cam.release()
        return False

    cv2.imwrite(
        IMAGE_PATH,
        frame,
        [int(cv2.IMWRITE_JPEG_QUALITY), JPEG_QUALITY]
    )

    cam.release()
    print("📸 Image captured")
    return True

# =========================
# DESCRIBE IMAGE
# =========================
def describe_image():
    try:
        img = Image.open(IMAGE_PATH)
        img.thumbnail((512, 512))

        response = model.generate_content([
            """You are an AI vision assistant.

Rules:
- Identify ONLY the main object in front or center.
- If text is visible, read ONLY the text.
- Keep output VERY SHORT (1–4 words).
- No punctuation, no explanation.
- Prefer actions if visible.

Examples:
person walking
dog running
cat sleeping
stop sign
exit
no smoking

If nothing important:
nothing
""",
            img
        ])

        return clean_output(response.text)

    except Exception as e:
        print("❌ AI Error:", e)
        return "nothing"

# =========================
# MAIN LOOP
# =========================
print("🔘 Press button to capture and describe...")

try:
    while True:
        if GPIO.input(BUTTON_PIN) == GPIO.LOW:
            print("\n👉 Button pressed!")

            if capture_image():
                description = describe_image()

                print("\n=== AI OUTPUT ===")
                print(description)

                speak(description)

            time.sleep(2)

        time.sleep(0.1)

except KeyboardInterrupt:
    print("\n🛑 Exiting...")

finally:
    GPIO.cleanup()
