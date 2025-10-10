import os
import json
import hashlib
from datetime import datetime
from typing import Dict, List, Any
from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_ANON_KEY")  # Note: using ANON_KEY as per env vars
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
        # Add timestamp
        note = note.copy()
        note['created_at'] = datetime.now().isoformat()

        # Check uniqueness
        content_hash = hashlib.md5((note.get("transcript","") + note.get("notes","")).encode()).hexdigest()
        existing_notes = self.list_notes(user_id)
        for n in existing_notes:
            existing_hash = hashlib.md5((n.get("transcript","") + n.get("notes","")).encode()).hexdigest()
            if existing_hash == content_hash:
                return  # Skip duplicate

        if self._use_supabase:
            try:
                self._client.table("notes").insert({"user_id": user_id, "transcript": note.get("transcript",""), "notes": note.get("notes",""), "created_at": note['created_at']}).execute()
                return
            except Exception:
                pass
        data = self._load_all()
        user_notes = data.get(user_id, [])
        user_notes.append(note)
        data[user_id] = user_notes
        self._save_all(data)

    def list_notes(self, user_id: str) -> List[Dict[str, Any]]:
        if self._use_supabase:
            try:
                resp = self._client.table("notes").select("*").eq("user_id", user_id).order("created_at", desc=True).execute()
                if resp and getattr(resp, 'data', None):
                    return resp.data
            except Exception:
                pass
        notes = self._load_all().get(user_id, [])
        # Sort by created_at desc
        notes.sort(key=lambda x: x.get('created_at', ''), reverse=True)
        return notes
