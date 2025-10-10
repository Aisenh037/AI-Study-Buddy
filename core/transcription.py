import os
import urllib.request
import tempfile
from typing import Any, Dict, Optional

__all__ = ["download_audio", "transcribe_audio", "extract_text", "extract_text_from_pdf", "extract_text_from_docx"]


def download_audio(source: str, dest_dir: Optional[str] = None) -> str:
    """Download an http(s) audio URL, YouTube URL, or return a local path. Raises on failure."""
    if dest_dir is None:
        dest_dir = tempfile.gettempdir()
    # Accept local path
    if os.path.exists(source):
        return source
    if source.startswith("http://") or source.startswith("https://"):
        # Check if YouTube
        if "youtube.com" in source or "youtu.be" in source:
            try:
                import yt_dlp
                os.makedirs(dest_dir, exist_ok=True)
                ydl_opts = {
                    'outtmpl': os.path.join(dest_dir, '%(title)s.%(ext)s'),
                    'format': 'bestaudio/best',
                    'postprocessors': [{
                        'key': 'FFmpegExtractAudio',
                        'preferredcodec': 'mp3',
                        'preferredquality': '192',
                    }],
                }
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    info = ydl.extract_info(source, download=True)
                    filename = ydl.prepare_filename(info)
                    # Replace ext with mp3
                    base, _ = os.path.splitext(filename)
                    local_path = base + '.mp3'
                    return local_path
            except Exception as e:
                raise RuntimeError(f"Failed to download YouTube audio from {source}: {e}")
        else:
            # Regular http download
            os.makedirs(dest_dir, exist_ok=True)
            filename = os.path.basename(source.split("?")[0]) or "downloaded_audio"
            local_path = os.path.join(dest_dir, filename)
            try:
                with urllib.request.urlopen(source, timeout=30) as resp, open(local_path, "wb") as out:
                    out.write(resp.read())
                return local_path
            except Exception as e:
                raise RuntimeError(f"Failed to download audio from {source}: {e}")
    raise ValueError(f"Unsupported audio source: {source}")


def transcribe_audio(audio_path: str) -> Dict[str, str]:
    """Transcribe audio using SpeechRecognition (Google) if available.
    Returns {'text': "..."}; returns empty text if recognizer not available or speech not understood.
    """
    # Validate path
    if not audio_path or not os.path.exists(audio_path):
        raise FileNotFoundError(f"Audio file not found: {audio_path}")

    try:
        import speech_recognition as sr  # optional dependency
    except Exception:
        # recognizer not installed -> safe fallback
        return {"text": ""}

    r = sr.Recognizer()
    try:
        with sr.AudioFile(audio_path) as source:
            audio = r.record(source)
        try:
            text = r.recognize_google(audio)
            return {"text": text}
        except sr.UnknownValueError:
            return {"text": ""}
        except sr.RequestError as e:
            raise RuntimeError(f"Speech recognition service error: {e}")
    except Exception as e:
        raise RuntimeError(f"Failed to process audio: {e}")


def extract_text(result: Any) -> str:
    """Normalize transcription result into a plain string."""
    if isinstance(result, dict) and "text" in result:
        return result["text"] or ""
    if isinstance(result, list):
        parts = []
        for seg in result:
            if isinstance(seg, dict) and "text" in seg:
                parts.append(seg["text"])
            elif isinstance(seg, str):
                parts.append(seg)
        return " ".join(parts).strip()
    if isinstance(result, str):
        return result
    return str(result)


def extract_text_from_pdf(file) -> str:
    try:
        from PyPDF2 import PdfReader
    except Exception:
        raise RuntimeError("PyPDF2 is required to extract text from PDF files")
    reader = PdfReader(file)
    text = ""
    for page in reader.pages:
        page_text = page.extract_text() or ""
        text += page_text
    return text


def extract_text_from_docx(file) -> str:
    try:
        from docx import Document
    except Exception:
        raise RuntimeError("python-docx is required to extract text from .docx files")
    doc = Document(file)
    text = ""
    for para in doc.paragraphs:
        text += para.text + "\n"
    return text
