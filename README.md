# Local AI-Powered CRUD API

FastAPI + SQLite + Ollama (Llama 3.2), running as a systemd service.
Your notes and the model stay on your machine.

## Setup (Linux)

Requires Python 3.9+ (with `venv`), systemd and [Ollama](https://ollama.com/download).

```bash
bash install.sh
```

Open http://127.0.0.1:8000/docs for the interactive API docs.

## Endpoints

| Method | Path | Purpose |
|--------|------|---------|
| GET | /health | API status |
| POST | /notes | Create a note |
| GET | /notes | List notes |
| GET | /notes/{id} | Read a note |
| PUT | /notes/{id} | Update a note |
| DELETE | /notes/{id} | Delete a note |
| POST | /ask | Ask about your 20 newest notes |

## Try it

```bash
curl -X POST http://127.0.0.1:8000/notes -H "Content-Type: application/json" \
  -d '{"title":"Meeting","content":"Project demo is on Friday at 3 PM"}'

curl -X POST http://127.0.0.1:8000/ask -H "Content-Type: application/json" \
  -d '{"question":"When is the demo?"}'
```

## Service commands

```bash
systemctl status ai-crud
journalctl -u ai-crud -f
sudo systemctl restart ai-crud
```

## Note

There is no authentication, so the service listens on localhost only.
Add authentication before exposing it to a network.
