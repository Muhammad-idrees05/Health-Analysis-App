import streamlit as st
import google.generativeai as genai
from PIL import Image
import io

# ============================
# CONFIGURE GEMINI API KEY
# ============================
API_KEY = "AIzaSyAmnagkH98xZ8aSZg95FJwnlqus4FJLfbY"  # 🔑 Replace with your actual key
genai.configure(api_key=API_KEY)

# ============================
# MODEL CONFIGURATION
# ============================
generation_config = {
    "temperature": 0.7,
    "top_p": 0.9,
    "top_k": 40,
    "max_output_tokens": 512,
    "response_mime_type": "text/plain"
}

# ============================
# STREAMLIT APP LAYOUT
# ============================
st.set_page_config(page_title="AI Diagnostic App", page_icon="🧠", layout="centered")
st.title("🩺 AI Diagnostic Image Analyzer")
st.write(
    "Upload an image and let the AI provide a detailed diagnostic report."
)

# ============================
# IMAGE UPLOAD
# ============================
upload_files = st.file_uploader(
    " Upload one or more images",
    type=["png", "jpg", "jpeg"],
    accept_multiple_files=True
)

# ============================
# SIMPLIFIED PROMPT
# ============================
simplified_prompt = """
You are an AI diagnostic assistant for images.
1. Describe the image clearly: objects, colors, shapes, environment.
2. Identify key patterns or features.
3. Give possible interpretations:
   - Medical: abnormalities, symptoms.
   - Agricultural: disease, nutrient deficiency, crop health.
   - Technical: faults, object type.
4. Recommend logical next steps or actions.
Tone: Professional, clear, and informative.
"""

# ============================
# PICK A GEMINI MODEL
# ============================
available_models = genai.list_models()
model_name = None
for m in available_models:
    if "gemini" in m.name.lower():
        model_name = m.name
        break

if model_name is None:
    st.error(
        " No Gemini-compatible model found. Please check your API access or quota."
    )
else:
    model = genai.GenerativeModel(
        model_name=model_name,
        generation_config=generation_config
    )

    # ============================
    # ANALYZE BUTTON
    # ============================
    if st.button(" Analyze Images"):
        if not upload_files:
            st.warning(" Please upload at least one image to analyze.")
        else:
            for file in upload_files:
                st.subheader(f"Analyzing {file.name}...")
                try:
                    image_format = file.name.split('.')[-1].lower()
                    mime_type = "image/jpeg" if image_format in ["jpg", "jpeg"] else "image/png"
                    image_data = file.getvalue()
                    image_part = {"mime_type": mime_type, "data": image_data}
                    prompt_parts = [image_part, simplified_prompt]

                    with st.spinner(f" Generating report for {file.name}..."):
                        response = model.generate_content(prompt_parts)

                    # Safely extract text from response
                    text_output = ""
                    if hasattr(response, "candidates") and len(response.candidates) > 0:
                        for part in response.candidates[0].content:
                            if hasattr(part, "text"):
                                text_output += part.text
                    else:
                        text_output = " No response from the model. This may be due to API quota limits or invalid API key."

                    st.success(" Analysis Complete!")
                    st.subheader("Diagnostic Report")
                    st.write(text_output)

                except Exception as e:
                    st.error(
                        f" Error analyzing {file.name}: {e}\n\n"
                        " Possible reasons:\n"
                        "- API key is invalid\n"
                        "- Quota exceeded for Free Tier\n"
                        "- Large image size\n\n"
                        "Please check your API key and quota at https://ai.dev/usage"
                    )
