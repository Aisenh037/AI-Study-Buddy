import os
import re
from typing import List
from dotenv import load_dotenv

load_dotenv()


def _split_sentences(text: str) -> List[str]:
    sents = re.split(r'(?<=[.!?])\s+', text.strip())
    return [s.strip() for s in sents if s.strip()]


def _rank_sentences(sentences: List[str]) -> List[str]:
    keywords = {"important", "note", "summary", "conclusion", "key", "remember", "because", "therefore", "first", "second", "finally"}
    ranks = []
    for s in sentences:
        score = len(s.split())
        lower = s.lower()
        for kw in keywords:
            if kw in lower:
                score += 6
        if re.search(r'\bis\b|\bare\b|\bmeans\b', lower):
            score += 2
        ranks.append((score, s))
    ranks.sort(reverse=True)
    return [s for _, s in ranks]


def _local_generate_notes(transcript_text: str, max_sentences: int = 8) -> str:
    if not transcript_text or not transcript_text.strip():
        return "No content to generate notes from."
    sents = _split_sentences(transcript_text)
    if not sents:
        return "No sentences found."
    title = sents[0]
    if len(title.split()) > 12:
        title = " ".join(title.split()[:12]) + "..."
    ranked = _rank_sentences(sents)
    selected = ranked[:max_sentences]
    md = f"# {title}\n\n"
    md += "## Key Points\n\n"
    for s in selected:
        md += f"- {s}\n"
    md += "\n## Suggested Study Questions\n\n"
    for i, s in enumerate(selected[:min(5, len(selected))], 1):
        short = s if len(s) < 120 else s[:117] + "..."
        q = f"What is the main idea of: \"{short}\"?"
        md += f"{i}. {q}\n"
    md += "\n## Full Transcript (truncated)\n\n"
    md += transcript_text.strip()[:2000] + ("..." if len(transcript_text.strip()) > 2000 else "")
    return md


def generate_notes(transcript_text: str, max_sentences: int = 8) -> str:
    google_api_key = os.environ.get("GOOGLE_API_KEY")
    if google_api_key:
        try:
            import google.generativeai as genai  # type: ignore
            genai.configure(api_key=google_api_key)
            # For now, use Gemini if available
            model = genai.GenerativeModel('gemini-pro')
            prompt = f"Generate concise notes from this transcript, including key points, study questions, and a summary. Limit to {max_sentences} key points.\n\nTranscript: {transcript_text}"
            response = model.generate_content(prompt)
            return response.text if response else _local_generate_notes(transcript_text, max_sentences)
        except Exception:
            pass
    return _local_generate_notes(transcript_text, max_sentences=max_sentences)
