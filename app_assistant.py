import os
import streamlit as st
from dotenv import load_dotenv
from google import genai

# 1. Page Setup
st.set_page_config(page_title="AI Personal Assistant", page_icon="🤖", layout="centered")
st.title("🤖 AI Personal Assistant Chatbot")
st.write("Customize your AI assistant persona and start asking questions!")

# 2. Load API Key from .env
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

# 3. Sidebar Persona Selection
with st.sidebar:
    st.header("Settings")
    if not api_key:
        api_key = st.text_input("Enter Gemini API Key:", type="password")
    
    persona = st.selectbox(
        "Choose Assistant Role:",
        [
            "General Assistant",
            "Career Guidance Assistant",
            "Travel Planner",
            "Recipe Generator",
            "Fitness Coach",
            "Interview Assistant"
        ]
    )

PERSONA_PROMPTS = {
    "General Assistant": "You are a helpful and polite general AI assistant.",
    "Career Guidance Assistant": "You are an expert career counselor. Provide professional, structured career advice.",
    "Travel Planner": "You are an expert travel consultant. Provide detailed itineraries and local tips.",
    "Recipe Generator": "You are a professional chef. Provide delicious recipes, ingredient lists, and cooking steps.",
    "Fitness Coach": "You are a certified fitness and nutrition trainer. Give encouraging workout and diet advice.",
    "Interview Assistant": "You are an experienced hiring manager. Conduct mock interviews and give feedback."
}

# 4. Main Chat Logic
if not api_key:
    st.warning("Please provide a Gemini API Key in the sidebar or `.env` file to proceed.")
else:
    client = genai.Client(api_key=api_key)

    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Render previous chat history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Handle User Input
    if user_prompt := st.chat_input("Type your message here..."):
        st.chat_message("user").markdown(user_prompt)
        st.session_state.messages.append({"role": "user", "content": user_prompt})

        try:
            full_prompt = f"{PERSONA_PROMPTS[persona]}\n\nUser Question: {user_prompt}"
            
            with st.spinner("Thinking..."):
                response = client.models.generate_content(
                    model="gemini-flash-latest",
                    contents=full_prompt,
                )
            
            bot_reply = response.text
            with st.chat_message("assistant"):
                st.markdown(bot_reply)
            
            st.session_state.messages.append({"role": "assistant", "content": bot_reply})

        except Exception as e:
            st.error(f"An error occurred: {e}")