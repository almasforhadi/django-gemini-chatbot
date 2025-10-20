import os
from django.shortcuts import render
from dotenv import load_dotenv
import google.generativeai as genai
import logging

# Load environment variables
load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# Setup logging
logger = logging.getLogger(__name__)

# Get a valid model dynamically
available_models = genai.list_models()
valid_model_name = None
for m in available_models:
    if "generateContent" in getattr(m, "supported_generation_methods", []):
        valid_model_name = m.name
        break

if not valid_model_name:
    logger.error("No valid model available for generateContent")
    raise RuntimeError("No valid generative model found.")

# Instantiate the model once
model = genai.GenerativeModel(model_name=valid_model_name)

def ai_chat(request):
    response_text = ""
    if request.method == "POST":
        user_input = request.POST.get("question", "").strip()
        if not user_input:
            response_text = "Please type a question."
        else:
            try:
                response = model.generate_content(user_input)
                # Some SDKs use .text or .output_text
                response_text = getattr(response, "text", str(response))
            except Exception as e:
                logger.error(f"AI generation error: {e}")
                response_text = f"Error generating response: {str(e)}"

    return render(request, "index.html", {"response": response_text})
