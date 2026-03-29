import google.generativeai as genai
from PIL import Image

genai.configure(api_key="AIzaSyBFarvaLTBGnLqv0ndmcaRlA9HMdtF55C4")

model = genai.GenerativeModel("gemini-2.5-flash")

img = Image.open("test.png")

response = model.generate_content([
    "Describe this image in detail.",
    img
])

print(response.text)

