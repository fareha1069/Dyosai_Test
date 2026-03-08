from langchain_google_genai import GoogleGenerativeAI

import os
os.environ["GOOGLE_API_KEY"] = "AIzaSyBmt0jWAVwM706OJFaIBlDNsthOgAUOZ50"
print ("GOOGLE_API_KEY set successfully.",  os.environ["GOOGLE_API_KEY"] )
model = GoogleGenerativeAI(model="gemini-1.5-flash")

print(model.invoke("hello"))