import streamlit as st
import subprocess
import os
import time
from google import genai

# --- 1. PAGE CONFIG & STYLE ---
st.set_page_config(page_title="Gemini Pro + Video Lab", page_icon="✨", layout="wide")

# Custom CSS for a sleek look
st.markdown("""
    <style>
    .stApp { background-color: #0e1117; color: white; }
    .stChatInput { bottom: 20px; }
    </style>
    """, unsafe_allow_html=True)

# --- 2. BACKEND SETUP (Gemini & Paths) ---
GEMINI_KEY = "AIzaSyBnWeD-WTu66sr9xXYNPWinXgDlDs-kOds"
if "client" not in st.session_state:
    st.session_state.client = genai.Client(api_key=GEMINI_KEY)

if "messages" not in st.session_state:
    st.session_state.messages = []

# --- 3. SIDEBAR: VIDEO ENHANCEMENT & SETTINGS ---
with st.sidebar:
    st.title("⚙️ AI Control Center")

    # --- SECTION: VIDEO ENHANCER ---
    st.header("🎬 Video Quality Lab")
    uploaded_video = st.file_uploader("Upload video to enhance (Free)", type=["mp4", "mov"])

    if uploaded_video:
        st.video(uploaded_video)
        if st.button("✨ Enhance Video Quality"):
            # Save temporary file
            with open("input_tmp.mp4", "wb") as f:
                f.write(uploaded_video.read())

            with st.status("🚀 Local AI is processing...", expanded=True) as status:
                # Command for the free tool you downloaded
                # -s 2 means 2x quality boost
                cmd = "realesrgan-ncnn-vulkan.exe -i input_tmp.mp4 -o enhanced_out.mp4 -n realesr-animevideov3 -s 2"

                try:
                    subprocess.run(cmd, shell=True, check=True)
                    status.update(label="✅ Video Enhanced!", state="complete")

                    if os.path.exists("enhanced_out.mp4"):
                        with open("enhanced_out.mp4", "rb") as file:
                            st.download_button(
                                label="📥 Download High Quality Video",
                                data=file,
                                file_name="enhanced_video.mp4",
                                mime="video/mp4"
                            )
                except Exception as e:
                    st.error(f"Error: Ensure the .exe is in the folder! {e}")

    st.divider()

    # --- SECTION: CHAT SETTINGS ---
    persona = st.selectbox("Choose AI Personality:",
                           ("Helpful Assistant", "Professional Coder", "Witty Storyteller", "Sarcastic Robot"))

    persona_map = {
        "Helpful Assistant": "You are a kind and helpful assistant.",
        "Professional Coder": "You are an expert Python developer. Give concise, clean code.",
        "Witty Storyteller": "You are a creative writer who uses metaphors and humor.",
        "Sarcastic Robot": "You are a highly advanced AI who is slightly annoyed by humans."
    }

    if st.button("🗑️ Clear Chat History"):
        st.session_state.messages = []
        st.rerun()

# --- 4. MAIN CHAT INTERFACE ---
st.title("✨ Gemini AI Chat")

# Display History
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat Input Logic
if prompt := st.chat_input("What's on your mind?"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        try:
            full_prompt = f"System Instruction: {persona_map[persona]}\n\nUser: {prompt}"
            response = st.session_state.client.models.generate_content(
                model='gemini-2.5-flash-lite',
                contents=full_prompt
            )
            st.markdown(response.text)
            st.session_state.messages.append({"role": "assistant", "content": response.text})
        except Exception as e:
            st.error(f"API Error: {e}")