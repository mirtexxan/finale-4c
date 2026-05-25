from pathlib import Path
from flask import Flask, render_template
from flask import request, jsonify, redirect, url_for, send_from_directory
import sqlite3
import os
import markdown
from werkzeug.utils import secure_filename
from uuid import uuid4

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024

BASE_DIR = Path(__file__).resolve().parent
README_FILE = BASE_DIR / "README.md"
LEGACY_NOTES_FILE = BASE_DIR / "classroom_release_notes.md"

ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}


def resolve_db_path() -> Path:
    """Resolve DB location for local runs and serverless environments."""
    env_db_path = os.getenv("NOTES_DB_PATH")
    if env_db_path:
        return Path(env_db_path)

    if os.getenv("VERCEL") and Path("/tmp").exists():
        return Path("/tmp") / "classroom_notes.sqlite3"

    return BASE_DIR / "classroom_notes.sqlite3"


DB_PATH = resolve_db_path()


def resolve_uploads_path() -> Path:
    """Store uploads in writable path for local and serverless environments."""
    env_uploads_path = os.getenv("UPLOADS_DIR")
    if env_uploads_path:
        return Path(env_uploads_path)

    if os.getenv("VERCEL") and Path("/tmp").exists():
        return Path("/tmp") / "gallery_uploads"

    return BASE_DIR / "static" / "uploads"


UPLOADS_PATH = resolve_uploads_path()


def get_db_connection() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_db_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                author TEXT NOT NULL,
                message TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS photos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                uploader TEXT NOT NULL,
                caption TEXT NOT NULL,
                filename TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
            )
            """
        )

        conn.execute(
            "UPDATE notes SET author = ? WHERE lower(author) = lower(?)",
            ("il Prof.", "Server Spawn"),
        )

        starter_messages = ["aura!", "figo prof!", "daniiiiiiiiiiiil", "labarberaaaaaaaa"]
        for message in starter_messages:
            exists = conn.execute(
                "SELECT 1 FROM notes WHERE lower(message) = lower(?) LIMIT 1",
                (message,),
            ).fetchone()
            if not exists:
                conn.execute(
                    "INSERT INTO notes (author, message) VALUES (?, ?)",
                    ("il Prof.", message),
                )

        conn.commit()


def is_allowed_image(filename: str) -> bool:
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    return ext in ALLOWED_IMAGE_EXTENSIONS


def ensure_uploads_dir() -> None:
    UPLOADS_PATH.mkdir(parents=True, exist_ok=True)


def load_release_notes() -> str:
    """Load release notes from README for both GitHub and website rendering."""
    source_file = README_FILE if README_FILE.exists() else LEGACY_NOTES_FILE
    if not source_file.exists():
        return "<h1>Release notes non trovate</h1><p>Nessun file markdown disponibile (README.md o classroom_release_notes.md).</p>"

    text = source_file.read_text(encoding="utf-8")
    return markdown.markdown(
        text,
        extensions=["extra", "sane_lists", "nl2br"],
        output_format="html",
    )


@app.route("/")
def index():
    release_notes_html = load_release_notes()
    return render_template("index.html", release_notes_html=release_notes_html)


@app.route("/guestbook", methods=["GET"])
def guestbook():
    return render_template("guestbook.html")


@app.route("/gallery", methods=["GET"])
def gallery():
    status = request.args.get("status", "")

    try:
        with get_db_connection() as conn:
            rows = conn.execute(
                """
                SELECT id, uploader, caption, filename,
                       strftime('%d/%m/%Y %H:%M', created_at) AS created_at
                FROM photos
                ORDER BY id DESC
                """
            ).fetchall()
    except sqlite3.Error:
        rows = []
        status = "db-error"

    photos = [dict(row) for row in rows]
    return render_template("gallery.html", photos=photos, status=status)


@app.route("/gallery/upload", methods=["POST"])
def gallery_upload():
    uploader = (request.form.get("uploader") or "Anonimo").strip()[:30] or "Anonimo"
    caption = (request.form.get("caption") or "").strip()[:140]
    file = request.files.get("photo")

    if not file or not file.filename:
        return redirect(url_for("gallery", status="missing-file"))

    original_name = secure_filename(file.filename)
    if not original_name or not is_allowed_image(original_name):
        return redirect(url_for("gallery", status="invalid-type"))

    ext = original_name.rsplit(".", 1)[-1].lower()
    unique_name = f"{uuid4().hex}.{ext}"

    try:
        ensure_uploads_dir()
        save_path = UPLOADS_PATH / unique_name
        file.save(str(save_path))

        with get_db_connection() as conn:
            conn.execute(
                "INSERT INTO photos (uploader, caption, filename) VALUES (?, ?, ?)",
                (uploader, caption, unique_name),
            )
            conn.commit()
    except (OSError, sqlite3.Error):
        return redirect(url_for("gallery", status="upload-error"))

    return redirect(url_for("gallery", status="uploaded"))


@app.route("/gallery/delete/<int:photo_id>", methods=["POST"])
def gallery_delete(photo_id: int):
    try:
        with get_db_connection() as conn:
            row = conn.execute(
                "SELECT filename FROM photos WHERE id = ?",
                (photo_id,),
            ).fetchone()

            if not row:
                return redirect(url_for("gallery", status="photo-not-found"))

            conn.execute("DELETE FROM photos WHERE id = ?", (photo_id,))
            conn.commit()
    except sqlite3.Error:
        return redirect(url_for("gallery", status="delete-error"))

    file_path = UPLOADS_PATH / row["filename"]
    try:
        if file_path.exists():
            file_path.unlink()
    except OSError:
        # If file deletion fails, DB stays consistent and gallery still works.
        pass

    return redirect(url_for("gallery", status="deleted"))


@app.route("/uploads/<path:filename>", methods=["GET"])
def uploaded_file(filename: str):
    ensure_uploads_dir()
    return send_from_directory(str(UPLOADS_PATH), filename)


@app.route("/api/notes", methods=["GET"])
def list_notes():
    try:
        with get_db_connection() as conn:
            rows = conn.execute(
                """
                SELECT id, author, message,
                       strftime('%d/%m/%Y %H:%M', created_at) AS created_at
                FROM notes
                ORDER BY id DESC
                """
            ).fetchall()
    except sqlite3.Error as exc:
        return jsonify({"error": f"Errore database: {exc}"}), 500

    notes = [dict(row) for row in rows]
    return jsonify(notes)


@app.route("/api/notes/random", methods=["GET"])
def random_notes():
    raw_limit = request.args.get("limit", "8")
    try:
        limit = max(1, min(int(raw_limit), 20))
    except ValueError:
        limit = 8

    try:
        with get_db_connection() as conn:
            rows = conn.execute(
                """
                SELECT id, author, message,
                       strftime('%d/%m/%Y %H:%M', created_at) AS created_at
                FROM notes
                ORDER BY RANDOM()
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
    except sqlite3.Error as exc:
        return jsonify({"error": f"Errore database: {exc}"}), 500

    return jsonify([dict(row) for row in rows])


@app.route("/api/notes", methods=["POST"])
def create_note():
    payload = request.get_json(silent=True) or {}
    author = str(payload.get("author", "")).strip()[:30] or "Anonimo"
    message = str(payload.get("message", "")).strip()[:280]

    if not message:
        return jsonify({"error": "Messaggio obbligatorio"}), 400

    try:
        with get_db_connection() as conn:
            cursor = conn.execute(
                "INSERT INTO notes (author, message) VALUES (?, ?)",
                (author, message),
            )
            conn.commit()

            note_id = cursor.lastrowid
            row = conn.execute(
                """
                SELECT id, author, message,
                       strftime('%d/%m/%Y %H:%M', created_at) AS created_at
                FROM notes
                WHERE id = ?
                """,
                (note_id,),
            ).fetchone()
    except sqlite3.Error as exc:
        return jsonify({"error": f"Errore database: {exc}"}), 500

    return jsonify(dict(row)), 201


@app.route("/api/notes/<int:note_id>", methods=["DELETE"])
def delete_note(note_id: int):
    try:
        with get_db_connection() as conn:
            cursor = conn.execute("DELETE FROM notes WHERE id = ?", (note_id,))
            conn.commit()
    except sqlite3.Error as exc:
        return jsonify({"error": f"Errore database: {exc}"}), 500

    if cursor.rowcount == 0:
        return jsonify({"error": "Nota non trovata"}), 404

    return jsonify({"status": "deleted", "id": note_id})


@app.route("/health")
def health():
    return {"status": "ok", "db_path": str(DB_PATH)}


try:
    init_db()
except sqlite3.Error:
    # Endpoints will return a readable error payload if DB initialization fails.
    pass


if __name__ == "__main__":
    app.run()
