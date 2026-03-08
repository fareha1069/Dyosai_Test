from langchain_google_genai import GoogleGenerativeAI

import os
os.environ["GOOGLE_API_KEY"] = "AIzaSyC8YkEpXRtIwVRfPJkTUILUwpEBPegdtSc"

model = GoogleGenerativeAI(model="gemini-2.0-flash")

print(model.invoke("hello"))