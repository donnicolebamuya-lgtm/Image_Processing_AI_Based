import subprocess

# Text to speak
text = "Hello, this is your Raspberry Pi speaking!"

# Use espeak directly
# -v : voice (en-us, en-gb, en+f3 for female)
# -s : speed in words per minute
# -p : pitch (0-99, default ~50)
subprocess.run(['espeak', '-v', 'en-us', '-s', '150', '-p', '50', text])