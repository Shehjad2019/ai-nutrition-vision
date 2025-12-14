import os
import io
import base64
import streamlit as st
from PIL import Image
from dotenv import load_dotenv
from openai import OpenAI

# --------------------------------------------------
# Load environment variables
# --------------------------------------------------
load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

client = OpenAI(api_key=OPENAI_API_KEY)

# --------------------------------------------------
# Helper: Encode image to Base64
# --------------------------------------------------
def encode_image_to_base64(image):
    buffer = io.BytesIO()
    image_format = image.format or "JPEG"
    image.save(buffer, format=image_format)
    return base64.b64encode(buffer.getvalue()).decode("utf-8")

# --------------------------------------------------
# Helper: Call OpenAI Vision model
# --------------------------------------------------
def query_openai_vision(client, image, prompt, model="gpt-4o", max_tokens=300):
    base64_image = encode_image_to_base64(image)

    messages = [
        {
            "role": "user",
            "content": [
                {"type": "text", "text": prompt},
                {
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:image/jpeg;base64,{base64_image}"
                    },
                },
            ],
        }
    ]

    try:
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            max_tokens=max_tokens,
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Error: {e}"

# --------------------------------------------------
# Prompts
# --------------------------------------------------
food_recognition_prompt = """
Context: I'm analyzing a food image for a calorie-tracking application.
Instruction: Identify the food item in the image.
Output: Provide the food name and a short description.
"""

structured_nutrition_prompt = """
You are a nutrition expert.

Analyze the food image and return ONLY a JSON object with:
- food_name
- serving_description
- calories
- fat_grams
- protein_grams
- confidence_level

No extra text. Use null if unknown.
"""

# --------------------------------------------------
# Streamlit UI
# --------------------------------------------------
st.set_page_config(page_title="AI Food Image Analyzer", page_icon="🍔")
st.title("🍽️ AI Food Image Analyzer")
st.write("Upload a food image and get AI-powered food recognition and nutrition insights.")

uploaded_file = st.file_uploader("Upload a food image", type=["jpg", "jpeg", "png"])

if uploaded_file:
    image = Image.open(uploaded_file)
    st.image(image, caption="Uploaded Image", use_container_width=True)

    analysis_type = st.radio(
        "Choose analysis type:",
        ["Food Description", "Nutrition Analysis (JSON)"]
    )

    if st.button("🔍 Analyze Food"):
        with st.spinner("Analyzing image with AI..."):
            if analysis_type == "Food Description":
                result = query_openai_vision(
                    client=client,
                    image=image,
                    prompt=food_recognition_prompt
                )
                st.markdown("### 🧠 AI Result")
                st.markdown(result)

            else:
                result = query_openai_vision(
                    client=client,
                    image=image,
                    prompt=structured_nutrition_prompt
                )
                st.markdown("### 🧮 Nutrition Data (JSON)")
                st.code(result, language="json")

# --------------------------------------------------
# Footer
# --------------------------------------------------
st.markdown("---")
st.caption("Built with Streamlit + OpenAI Vision 🚀")
