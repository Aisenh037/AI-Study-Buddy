import os
import json
from typing import Dict, List, Any
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY")
_LOCAL_PATH = os.environ.get("NOTES_STORAGE", os.path.join(os.getcwd(), "local_notes.json"))


class Storage:
    def __init__(self, path: str = None):
        self._path = path or _LOCAL_PATH
        self._use_supabase = bool(SUPABASE_URL and SUPABASE_KEY)
        if self._use_supabase:
            try:
                from supabase import create_client  # type: ignore
                self._client = create_client(SUPABASE_URL, SUPABASE_KEY)
            except Exception:
                # if supabase client fails to initialize, fall back to local
                self._use_supabase = False

    def _load_all(self) -> Dict[str, List[Dict[str, Any]]]:
        if os.path.exists(self._path):
            try:
                with open(self._path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}

    def _save_all(self, data: Dict[str, List[Dict[str, Any]]]) -> None:
        os.makedirs(os.path.dirname(self._path) or '.', exist_ok=True)
        with open(self._path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def save_note(self, user_id: str, note: Dict[str, Any]):
        """Save note locally or to Supabase table 'notes' if configured."""
        if self._use_supabase:
            try:
                # expects table 'notes' with columns (user_id, transcript, notes)
                self._client.table("notes").insert({"user_id": user_id, "transcript": note.get("transcript",""), "notes": note.get("notes","")}).execute()
                return
            except Exception:
                # on any supabase error, fallback to local file
                pass
        data = self._load_all()
        user_notes = data.get(user_id, [])
        user_notes.append(note)
        data[user_id] = user_notes
        self._save_all(data)

    def list_notes(self, user_id: str) -> List[Dict[str, Any]]:
        if self._use_supabase:
            try:
                resp = self._client.table("notes").select("*").eq("user_id", user_id).execute()
                if resp and getattr(resp, 'data', None):
                    return resp.data
            except Exception:
                # fallback to local if supabase query fails
                pass
        return self._load_all().get(user_id, [])
