from typing import Optional
import sqlite3
import uuid
from fastapi import FastAPI, Depends, HTTPException, Header, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path
import os

from app.database import get_db
from .auth import verify_password, create_session, destroy_session, require_auth
from .schemas import LoginRequest, BioIn, skillIn, projectIn, ContactIn, AchievementsIn, CertificationIn

app = FastAPI(title="Portfolio gwehj")
LOCAL_ORIGINS = [
    "http://127.0.0.1:5500",
    "http://localhost:5500",
    "http://127.0.0.1:8000",
    "http://localhost:8000",
]

env_origins = os.getenv("CORS_ORIGINS", "")
PROD_ORIGINS = [o.strip() for o in env_origins.split(",") if o.strip()]

ALLOWED_ORIGINS = LOCAL_ORIGINS + PROD_ORIGINS

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    """ENDPOINT sederhana untuk cek 'API-nya hidup apa enggak'."""
    return {"status": "online", "massage": "Portofolio API aktif"}

@app.get("/api/bio")
def get_bio(db: sqlite3.Connection = Depends(get_db)):
    row = db.execute("SELECT * FROM bio WHERE id = 1").fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="BIO belum diisi")
    return dict(row)

@app.get("/api/skills")
def get_skills(category: Optional[str] = None, db: sqlite3.Connection = Depends(get_db)):
    if category:
        rows = db.execute(
            "SELECT * FROM skills WHERE category = ? ORDER BY level DESC",
            (category,)
        ).fetchall()
    else:
        rows = db.execute(
            "SELECT * FROM skills ORDER BY category, level DESC"
        ).fetchall()
    return [dict(r) for r in rows]

@app.get("/api/projects")
def get_projects(featured: Optional[bool] = None, db: sqlite3.Connection = Depends(get_db)):
    if featured is True:
        rows = db.execute(
            "SELECT * FROM projects WHERE featured = 1 ORDER BY created_at DESC"
        ).fetchall()
    else:
        rows = db.execute(
            "SELECT * FROM projects ORDER BY created_at DESC"
        ).fetchall()
    return [dict(r) for r in rows]

@app.post("/api/login")
def login(payload: LoginRequest, db= Depends(get_db)):
    row = db.execute(
        "SELECT * FROM admin_users WHERE username = ?", (payload.username,)
    ).fetchone()

    if row is None or not verify_password(payload.password, row["password_hash"]):
        raise HTTPException(status_code=401,detail="Username atau password salah")
    token = create_session(payload.username)
    return {"token": token, "username": payload.username}

@app.post("/api/logout")
def logout(authorization: str = Header(None)):
    if authorization and authorization.startswith("Bearer "):
        destroy_session(authorization.split(" ", 1)[1])
    return {"status": "ok"}


@app.put("/api/bio")
def update_bio(payload: BioIn, user: str = Depends(require_auth), db= Depends(get_db)):
    db.execute("""
        INSERT INTO bio (id, name, role, tagline, description, email, location, update_at)
        VALUES (1, ?, ?, ?, ?, ?, ?, datetime('now'))
        ON CONFLICT(id) DO UPDATE SET
            name=excluded.name, role=excluded.role, tagline=excluded.tagline,
            description=excluded.description, email=excluded.email,
            location=excluded.location, update_at=datetime('now')
    """, (payload.name, payload.role, payload.tagline, payload.description, payload.email, payload.location))

    db.commit()
    return {"status": "ok"}

@app.post("/api/skills")
def create_skill(payload: skillIn, user: str = Depends(require_auth), db= Depends(get_db)):
    cur = db.execute(
        "INSERT INTO Skills (name, category, level) VALUES (?, ?, ?)",
        (payload.name, payload.category, payload.level))
    db.commit()
    return {"status": "ok", "id": cur.lastrowid}

@app.put("/api/skills/{skill_id}")
def update_skill(skill_id: int, payload: skillIn, user:str = Depends(require_auth), db= Depends(get_db)):
    cur = db.execute(
        "UPDATE skills SET name=?, category=?, level=? WHERE id=?",
        (payload.name, payload.category, payload.level, skill_id))
    db.commit()
    if cur.rowcount == 0:
        raise HTTPException(status_code=404, detail="Skill tidak ditemukan")
    return {"status": "ok"}

@app.delete("/api/skills/{skill_id}")
def delete_skill(skill_id: int, user: str = Depends(require_auth), db= Depends(get_db)):
    cur = db.execute("DELETE FROM skills WHERE id=?", (skill_id,))
    db.commit()
    if cur.rowcount == 0:
        raise HTTPException(status_code=404, detail="skills tidak ditemukan")
    return {"status": "ok"}

@app.post("/api/projects")
def create_project(payload: projectIn, user: str = Depends(require_auth), db= Depends(get_db)):
    cur = db.execute("""
        INSERT INTO projects (title, description, tech_stack, repo_url, demo_url, image_url, featured)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (payload.title, payload.description, payload.tech_stack, payload.repo_url, payload.demo_url, payload.image_url, int(payload.featured)))
    db.commit()
    return {"status": "ok", "id": cur.lastrowid}

@app.delete("/api/projects/{project_id}")
def delete_project(project_id: int, user: str = Depends(require_auth), db = Depends(get_db)):
    cur = db.execute("DELETE FROM projects WHERE id=?", (project_id,))
    db.commit()
    if cur.rowcount == 0:
        raise HTTPException(status_code=404, detail="Proyek tidk ditenukan")
    return {"status": "ok"}

@app.put("/api/projects/{project_id}")
def update_project(project_id: int, payload: projectIn, user: str = Depends(require_auth), db= Depends(get_db)):
    cur = db.execute("""
        UPDATE projects SET title=?, description=?, tech_stack=?, repo_url=?, demo_url=?, image_url=?, featured=?""", 
    (payload.title, payload.description, payload.tech_stack, payload.repo_url, payload.demo_url, payload.image_url, int(payload.featured), project_id))

    db.commit()

    if cur.rowcount == 0:
        raise HTTPException(status_code=404, detail="proyek gk ketemuu")
    return {"status": "ok"}

FRONTEND_DIR = Path(__file__).resolve().parent.parent.parent / "frontend"
UPLOAD_DIR = Path(__file__).resolve().parent.parent.parent / "frontend" / "asset" / "projects"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_EXT = {".png", ".jpg", ".jpeg", ".webp", ".gif"}
MAX_BYTES = 3 * 1024 * 1024 

@app.post("/api/upload")
async def upload_image(file: UploadFile = File(...), user: str = Depends(require_auth)):
    ext = Path(file.filename).suffix.lower()
    if ext not in ALLOWED_EXT:
        raise HTTPException(status_code=400, detail=f"FORMAT tidak didukung: {ext}")
    if not (file.content_type or "").startswith("image"):
        raise HTTPException(status_code=400, detail="apaan ini, filenya bukan gambar")

    contents = await file.read()
    if len(contents) > MAX_BYTES:
        raise HTTPException(status_code=400, detail="ukurannya kegedean, compres lagi sana wkwkkw, minimal 3 MB yaa")
    
    safe_name = f"{uuid.uuid4().hex}{ext}"
    (UPLOAD_DIR / safe_name).write_bytes(contents)

    return {"image_url": f"asset/projects/{safe_name}"}

@app.get("/api/contacts")
def get_contacts(db= Depends(get_db)):
    return [dict(r) for r in db.execute("SELECT * FROM contacts ORDER BY id").fetchall()]

@app.post("/api/contacts")
def create_contacts(payload: ContactIn, user: str = Depends(require_auth), db= Depends(get_db)):
    cur = db.execute("INSERT INTO contacts (platform, url, handle) VALUES (?, ?, ?)", (payload.platform, payload.url, payload.handle))
    db.commit()
    return {"status": "ok", "id": cur.lastrowid}

@app.delete("/api/contacts/{item_id}")
def delete_contacts(item_id: int, user: str = Depends(require_auth), db = Depends(get_db)):
    cur = db.execute("DELETE FROM contacts WHERE id=?", (item_id,)); db.commit()
    if cur.rowcount == 0: raise HTTPException(status_code=404, detail="tidak ditemukan")
    return {"status": "ok"}

@app.get("/api/achievements")
def get_achievements(db= Depends(get_db)):
    return [dict(r) for r in db.execute("SELECT * FROM achievements ORDER BY id DESC").fetchall()]

@app.post("/api/achievements")
def create_achievements(payload: AchievementsIn, user: str = Depends(require_auth), db=Depends(get_db)):
    cur = db.execute("INSERT INTO achievements (title, description, data_text) VALUES (?, ?, ?)", (payload.title, payload.description, payload.data_text))
    db.commit()
    return {"status": "ok", "id": cur.lastrowid}

@app.delete("/api/achievements/{item_id}")
def delete_achievements(item_id: int, user: str = Depends(require_auth), db = Depends(get_db)):
    cur = db.execute("DELETE FROM achievements WHERE id=?", (item_id,)); db.commit()
    if cur.rowcount == 0: raise HTTPException(status_code=404, detail="tidak ditemukan")
    return {"status": "ok"}

@app.get("/api/certifications")
def get_certifications(db= Depends(get_db)):
    return [dict(r) for r in db.execute("SELECT * FROM certifications ORDER BY id DESC").fetchall()]

@app.post("/api/certifications")
def create_certifications(payload: CertificationIn, user: str = Depends(require_auth), db=Depends(get_db)):
    cur = db.execute("INSERT INTO certifications (title, issuer, data_text, url) VALUES (?, ?, ?, ?)", (payload.title, payload.issuer, payload.data_text, payload.url))
    db.commit()
    return {"status": "ok", "id": cur.lastrowid}

@app.delete("/api/certifications/{item_id}")
def delete_certifications(item_id: int, user: str = Depends(require_auth), db = Depends(get_db)):
    cur = db.execute("DELETE FROM certifications WHERE id=?", (item_id,)); db.commit()
    if cur.rowcount == 0: raise HTTPException(status_code=404, detail="tidak ditemukan")
    return {"status": "ok"}



FRONTEND_DIR = Path(__file__).resolve().parent.parent.parent / "frontend"
app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")


