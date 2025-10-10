import os
import tempfile
import streamlit as st
import logging
from typing import Optional

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

from .auth import login_tab, signup_tab, display_user_info
from .transcription import download_audio, transcribe_audio, extract_text
from .content_generation import generate_notes
from .storage import Storage

storage = Storage()


def _save_tmp_uploaded(file_obj) -> str:
    tfd = tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file_obj.name)[1])
    file_obj.seek(0)
    tfd.write(file_obj.read())
    tfd.flush()
    tfd.close()
    return tfd.name


def run_streamlit():
    st.set_page_config(page_title="Lecture Voice → Notes", layout="wide")

    # Sidebar auth
    st.sidebar.title("Account")
    tab = st.sidebar.radio("Auth", ["Login", "Sign up", "Info"])
    if tab == "Login":
        login_tab()
    elif tab == "Sign up":
        signup_tab()
    else:
        display_user_info()

    # Main UI
    st.title("Lecture Voice → Notes — Modular Package")
    st.markdown("Upload audio, paste transcript, or provide an audio URL. Core logic lives in modular files.")

    col1, col2 = st.columns([1, 2])
    with col1:
        upload = st.file_uploader("Upload audio file", type=["wav", "mp3", "m4a", "flac"])
        audio_url = st.text_input("Audio URL (http/https) or YouTube URL")
        youtube_url = st.text_input("YouTube URL (alternative)")
        text_manual = st.text_area("Paste transcript (optional)")
        with st.expander("Options"):
            max_sentences = st.number_input("Max sentences", min_value=1, max_value=50, value=8)
            user_id = st.text_input("User id", value=(st.session_state.user.get("id") if "user" in st.session_state and st.session_state.user else "local_user"))
            use_api = st.checkbox("Call API instead of local processing (requires backend)", value=False)
            api_url = st.text_input("API URL (if using API)", value=os.environ.get("API_URL", "http://localhost:8000"))
        process = st.button("Transcribe & Generate Notes")

    with col2:
        output_placeholder = st.empty()

    if process:
        with st.spinner("Processing..."):
            local_path = ""
            if upload is not None:
                try:
                    local_path = _save_tmp_uploaded(upload)
                except Exception as e:
                    st.error(f"Failed saving file: {e}")
            elif youtube_url.strip():
                if not (youtube_url.startswith("http://") or youtube_url.startswith("https://")) or ("youtube.com" not in youtube_url and "youtu.be" not in youtube_url):
                    st.error("Please enter a valid YouTube URL.")
                else:
                    try:
                        local_path = download_audio(youtube_url)
                    except Exception as e:
                        st.error(f"Failed to download YouTube audio: {e}")
            elif audio_url.strip():
                if not (audio_url.startswith("http://") or audio_url.startswith("https://")):
                    st.error("Please enter a valid audio URL.")
                else:
                    try:
                        local_path = download_audio(audio_url)
                    except Exception as e:
                        st.error(f"Failed to download audio: {e}")

            if text_manual and text_manual.strip():
                transcript = text_manual.strip()
                notes = generate_notes(transcript, max_sentences=max_sentences)
            else:
                transcript = ""
                notes = ""
                if local_path:
                    try:
                        res = transcribe_audio(local_path)
                        transcript = extract_text(res)
                        if not transcript:
                            st.warning("No text produced. Install SpeechRecognition for local transcription or paste transcript.")
                        else:
                            notes = generate_notes(transcript, max_sentences=max_sentences)
                    except Exception as e:
                        st.error(f"Local transcription failed: {e}")
                else:
                    st.info("Provide audio, YouTube URL, audio URL, or paste transcript.")

            if transcript:
                output_placeholder.markdown("### Transcript\n\n" + transcript[:4000].replace("\n", "  \n"))
            if notes:
                st.subheader("Generated Notes")
                st.markdown(notes)
                storage.save_note(user_id or "local_user", {"transcript": transcript, "notes": notes})
                st.download_button("Download notes", notes, file_name=f"notes_{user_id or 'local'}.txt")

    # sidebar saved notes
    st.sidebar.markdown("---")
    st.sidebar.subheader("Saved notes (local/Supabase)")
    uid = (st.session_state.user.get("id") if "user" in st.session_state and st.session_state.user else "local_user")
    notes = storage.list_notes(uid)[:5]  # Show latest 5
    for i, n in enumerate(notes, 1):
        preview = n.get('notes','[no content]')[:100]
        timestamp = n.get('created_at', '')[:19]  # YYYY-MM-DDTHH:MM:SS
        if timestamp:
            preview += f" ({timestamp})"
        st.sidebar.markdown(f"**{i}.** {preview}")
