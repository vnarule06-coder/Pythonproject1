import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

DB_PATH = os.getenv("DB_PATH", str(Path(__file__).parent / "notes.db"))
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434")
MODEL = os.getenv("OLLAMA_MODEL", "llama3.2")


@contextmanager
def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        with conn:  # commits on success
            yield conn
    finally:
        conn.close()


with db() as conn:
    conn.execute(
        "CREATE TABLE IF NOT EXISTS notes ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, content TEXT NOT NULL)"
    )

app = FastAPI(title="Local AI CRUD API")


class Note(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    content: str = Field(min_length=1, max_length=5000)


class Question(BaseModel):
    question: str = Field(min_length=1, max_length=1000)


@app.get("/health")
def health():
    return {"status": "ok", "model": MODEL}


@app.post("/notes", status_code=201)
def create_note(note: Note):
    with db() as conn:
        cur = conn.execute(
            "INSERT INTO notes (title, content) VALUES (?, ?)", (note.title, note.content)
        )
    return {"id": cur.lastrowid, **note.model_dump()}


@app.get("/notes")
def list_notes():
    with db() as conn:
        return [dict(r) for r in conn.execute("SELECT * FROM notes ORDER BY id")]


@app.get("/notes/{note_id}")
def get_note(note_id: int):
    with db() as conn:
        row = conn.execute("SELECT * FROM notes WHERE id = ?", (note_id,)).fetchone()
    if row is None:
        raise HTTPException(404, "Note not found")
    return dict(row)


@app.put("/notes/{note_id}")
def update_note(note_id: int, note: Note):
    with db() as conn:
        cur = conn.execute(
            "UPDATE notes SET title = ?, content = ? WHERE id = ?",
            (note.title, note.content, note_id),
        )
    if cur.rowcount == 0:
        raise HTTPException(404, "Note not found")
    return {"id": note_id, **note.model_dump()}


@app.delete("/notes/{note_id}", status_code=204)
def delete_note(note_id: int):
    with db() as conn:
        cur = conn.execute("DELETE FROM notes WHERE id = ?", (note_id,))
    if cur.rowcount == 0:
        raise HTTPException(404, "Note not found")


@app.post("/ask")
def ask(q: Question):
    with db() as conn:
        rows = conn.execute("SELECT title, content FROM notes ORDER BY id DESC LIMIT 20").fetchall()
    context = "\n".join(f"- {r['title']}: {r['content']}" for r in rows) or "(no notes)"
    prompt = (
        "Answer using the notes below. If they don't contain the answer, say so.\n\n"
        f"Notes:\n{context}\n\nQuestion: {q.question}"
    )
    try:
        res = httpx.post(
            f"{OLLAMA_URL}/api/generate",
            json={"model": MODEL, "prompt": prompt, "stream": False},
            timeout=120,
        )
        res.raise_for_status()
    except httpx.HTTPError as e:
        raise HTTPException(503, f"Ollama request failed: {e}")
    return {"answer": res.json()["response"]}
