import os
import re
import json
from datetime import datetime, timezone
from pathlib import Path

from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import PlainTextResponse

app = FastAPI()

MAILBOX_DIR = Path(os.getenv("MAILBOX_DIR", "/mailbox"))
MAILBOX_SECRET = os.getenv("MAILBOX_SECRET", "changeme")

MAILBOX_DIR.mkdir(parents=True, exist_ok=True)


def slugify(text: str, max_len: int = 60) -> str:
    text = text.lower().strip()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[\s_]+", "-", text)
    text = re.sub(r"-+", "-", text).strip("-")
    return text[:max_len]


def write_email_markdown(data: dict) -> str:
    now = datetime.now(timezone.utc)
    subject = data.get("subject", "no-subject")
    slug = slugify(subject)
    filename = f"{now.strftime('%Y-%m-%d_%H-%M-%S')}_{slug}.md"

    sender = data.get("from", "unknown")
    to = data.get("to", "unknown")
    date = data.get("date", now.isoformat())
    text = data.get("text", "")
    html = data.get("html", "")

    body = text if text else html

    frontmatter = (
        f"---\n"
        f"from: {sender}\n"
        f"to: {to}\n"
        f"subject: {subject}\n"
        f"date: {date}\n"
        f"---\n"
    )

    filepath = MAILBOX_DIR / filename
    filepath.write_text(frontmatter + "\n" + body + "\n", encoding="utf-8")
    return filename


@app.post("/mail/incoming")
async def receive_email(request: Request):
    secret = request.headers.get("X-Mailbox-Secret", "")
    if secret != MAILBOX_SECRET:
        raise HTTPException(status_code=403, detail="Forbidden")

    try:
        data = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON")

    filename = write_email_markdown(data)
    return {"status": "ok", "filename": filename}


@app.get("/mail/messages")
async def list_messages(key: str = ""):
    if key != MAILBOX_SECRET:
        raise HTTPException(status_code=403, detail="Forbidden")

    files = sorted(MAILBOX_DIR.glob("*.md"), reverse=True)
    messages = []
    for f in files:
        content = f.read_text(encoding="utf-8")
        meta = {}
        if content.startswith("---"):
            parts = content.split("---", 2)
            if len(parts) >= 3:
                for line in parts[1].strip().split("\n"):
                    if ": " in line:
                        k, v = line.split(": ", 1)
                        meta[k.strip()] = v.strip()
        messages.append({"filename": f.name, **meta})
    return {"messages": messages}


@app.get("/mail/messages/{filename}")
async def read_message(filename: str, key: str = ""):
    if key != MAILBOX_SECRET:
        raise HTTPException(status_code=403, detail="Forbidden")

    # Prevent path traversal
    if "/" in filename or "\\" in filename or ".." in filename:
        raise HTTPException(status_code=400, detail="Invalid filename")

    filepath = MAILBOX_DIR / filename
    if not filepath.exists():
        raise HTTPException(status_code=404, detail="Not found")

    return PlainTextResponse(filepath.read_text(encoding="utf-8"))


@app.get("/mail/health")
async def health():
    return {"status": "ok", "mailbox_dir": str(MAILBOX_DIR)}
