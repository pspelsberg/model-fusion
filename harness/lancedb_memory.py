"""
Anti-Timeline LanceDB Memory Module
Manages `./.lancedb` with code_state (Upsert) and lessons_learned (Append-Only) tables,
enforcing causal filtering (`updated_at_slice <= current_slice_index`).
"""

import os
import json
import sqlite3
import math
import time
from typing import List, Dict, Any, Optional

DB_DIR = "./.lancedb"
SQLITE_DB_PATH = os.path.join(DB_DIR, "memory.db")

try:
    import lancedb # type: ignore
    HAS_LANCEDB = True
except ImportError:
    HAS_LANCEDB = False

def compute_simple_embedding(text: str, dim: int = 64) -> List[float]:
    """Generates a simple deterministic feature vector for text when an external embedding model is absent."""
    vec = [0.0] * dim
    words = text.lower().split()
    for w in words:
        h = sum(ord(c) for c in w)
        idx = h % dim
        vec[idx] += 1.0
    norm = math.sqrt(sum(v * v for v in vec))
    if norm > 0:
        vec = [v / norm for v in vec]
    return vec

def cosine_similarity(v1: List[float], v2: List[float]) -> float:
    if len(v1) != len(v2):
        return 0.0
    dot = sum(a * b for a, b in zip(v1, v2))
    return dot

class AntiTimelineMemory:
    def __init__(self, db_dir: str = DB_DIR):
        self.db_dir = db_dir
        os.makedirs(self.db_dir, exist_ok=True)
        
        self.use_native_lancedb = HAS_LANCEDB
        if self.use_native_lancedb:
            try:
                self.db = lancedb.connect(self.db_dir)
            except Exception as e:
                print(f"[!] LanceDB native connect failed ({e}), falling back to embedded memory engine.")
                self.use_native_lancedb = False

        if not self.use_native_lancedb:
            self._init_sqlite()

    def _init_sqlite(self) -> None:
        conn = sqlite3.connect(SQLITE_DB_PATH)
        c = conn.cursor()
        c.execute("""
            CREATE TABLE IF NOT EXISTS code_state (
                file_path TEXT PRIMARY KEY,
                content TEXT,
                slice_name TEXT,
                updated_at_slice INT,
                embedding_json TEXT,
                timestamp REAL
            )
        """)
        c.execute("""
            CREATE TABLE IF NOT EXISTS lessons_learned (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                slice_name TEXT,
                updated_at_slice INT,
                file_path TEXT,
                error_summary TEXT,
                fix_summary TEXT,
                archetype TEXT,
                embedding_json TEXT,
                timestamp REAL
            )
        """)
        conn.commit()
        conn.close()

    def upsert_code_state(self, file_path: str, content: str, slice_name: str, slice_index: int) -> None:
        """
        Upsert logic for code_state: deletes any old record for this path and adds the latest.
        """
        emb = compute_simple_embedding(content)
        ts = time.time()

        if self.use_native_lancedb:
            try:
                table_name = "code_state"
                data = [{
                    "file_path": file_path,
                    "content": content,
                    "slice_name": slice_name,
                    "updated_at_slice": slice_index,
                    "vector": emb,
                    "timestamp": ts
                }]
                if table_name in self.db.table_names():
                    tbl = self.db.open_table(table_name)
                    # Delete existing record for path (sanitized against filter injection)
                    safe_path = file_path.replace("'", "''")
                    tbl.delete(f"file_path = '{safe_path}'")
                    tbl.add(data)
                else:
                    self.db.create_table(table_name, data=data)
                return
            except Exception as e:
                print(f"[!] LanceDB native write failed ({e}), switching to sqlite storage.")
                self.use_native_lancedb = False
                self._init_sqlite()

        # SQLite Fallback Upsert
        conn = sqlite3.connect(SQLITE_DB_PATH)
        c = conn.cursor()
        c.execute("DELETE FROM code_state WHERE file_path = ?", (file_path,))
        c.execute(
            "INSERT INTO code_state (file_path, content, slice_name, updated_at_slice, embedding_json, timestamp) VALUES (?, ?, ?, ?, ?, ?)",
            (file_path, content, slice_name, slice_index, json.dumps(emb), ts)
        )
        conn.commit()
        conn.close()

    def add_lesson_learned(
        self, slice_name: str, slice_index: int, file_path: str,
        error_summary: str, fix_summary: str, archetype: str
    ) -> None:
        """
        Append-Only logic for lessons_learned: stores anonymized error fixes and syncs to OKF bundle.
        """
        combined_text = f"Error: {error_summary} Fix: {fix_summary}"
        emb = compute_simple_embedding(combined_text)
        ts = time.time()
        lesson_id = int(ts * 1000) % 100000

        # Sync to OKF Knowledge Bundle
        try:
            from harness.okf_bundle import sync_lesson_to_okf
            sync_lesson_to_okf(
                lesson_id=lesson_id,
                slice_name=slice_name,
                archetype=archetype,
                error_summary=error_summary,
                fix_summary=fix_summary,
                updated_at_slice=slice_index
            )
        except Exception as e:
            print(f"[!] OKF Lesson Sync Warning: {e}")

        if self.use_native_lancedb:
            try:
                table_name = "lessons_learned"
                data = [{
                    "slice_name": slice_name,
                    "updated_at_slice": slice_index,
                    "file_path": file_path,
                    "error_summary": error_summary,
                    "fix_summary": fix_summary,
                    "archetype": archetype,
                    "vector": emb,
                    "timestamp": ts
                }]
                if table_name in self.db.table_names():
                    tbl = self.db.open_table(table_name)
                    tbl.add(data)
                else:
                    self.db.create_table(table_name, data=data)
                return
            except Exception as e:
                print(f"[!] LanceDB append lesson failed ({e}), switching to sqlite storage.")
                self.use_native_lancedb = False
                self._init_sqlite()

        # SQLite Fallback Append
        conn = sqlite3.connect(SQLITE_DB_PATH)
        c = conn.cursor()
        c.execute(
            "INSERT INTO lessons_learned (slice_name, updated_at_slice, file_path, error_summary, fix_summary, archetype, embedding_json, timestamp) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (slice_name, slice_index, file_path, error_summary, fix_summary, archetype, json.dumps(emb), ts)
        )
        conn.commit()
        conn.close()

    def query_causal_lessons(self, query_text: str, current_slice_index: int, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Queries lessons learned using Causal Metadata Filter: updated_at_slice <= current_slice_index.
        """
        q_emb = compute_simple_embedding(query_text)

        if self.use_native_lancedb and "lessons_learned" in self.db.table_names():
            try:
                tbl = self.db.open_table("lessons_learned")
                results = tbl.search(q_emb).where(f"updated_at_slice <= {current_slice_index}").limit(limit).to_list()
                return results
            except Exception:
                pass

        # SQLite Fallback Causal Query
        conn = sqlite3.connect(SQLITE_DB_PATH)
        c = conn.cursor()
        c.execute(
            "SELECT slice_name, updated_at_slice, file_path, error_summary, fix_summary, archetype, embedding_json FROM lessons_learned WHERE updated_at_slice <= ?",
            (current_slice_index,)
        )
        rows = c.fetchall()
        conn.close()

        scored = []
        for r in rows:
            emb = json.loads(r[6])
            score = cosine_similarity(q_emb, emb)
            scored.append({
                "score": score,
                "slice_name": r[0],
                "updated_at_slice": r[1],
                "file_path": r[2],
                "error_summary": r[3],
                "fix_summary": r[4],
                "archetype": r[5]
            })

        scored.sort(key=lambda x: x["score"], reverse=True)
        return scored[:limit]

    def query_causal_code(self, query_text: str, current_slice_index: int, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Queries code state using Causal Metadata Filter: updated_at_slice <= current_slice_index.
        """
        q_emb = compute_simple_embedding(query_text)

        if self.use_native_lancedb and "code_state" in self.db.table_names():
            try:
                tbl = self.db.open_table("code_state")
                results = tbl.search(q_emb).where(f"updated_at_slice <= {current_slice_index}").limit(limit).to_list()
                return results
            except Exception:
                pass

        # SQLite Fallback Causal Query
        conn = sqlite3.connect(SQLITE_DB_PATH)
        c = conn.cursor()
        c.execute(
            "SELECT file_path, content, slice_name, updated_at_slice, embedding_json FROM code_state WHERE updated_at_slice <= ?",
            (current_slice_index,)
        )
        rows = c.fetchall()
        conn.close()

        scored = []
        for r in rows:
            emb = json.loads(r[4])
            score = cosine_similarity(q_emb, emb)
            scored.append({
                "score": score,
                "file_path": r[0],
                "content": r[1],
                "slice_name": r[2],
                "updated_at_slice": r[3]
            })

        scored.sort(key=lambda x: x["score"], reverse=True)
        return scored[:limit]
