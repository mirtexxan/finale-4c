from pathlib import Path

import markdown
from flask import Flask, jsonify, redirect, render_template, request, url_for
from werkzeug.utils import secure_filename
from vercel.blob.errors import BlobNotFoundError

from blob_storage import (
    blob_health,
    create_note as create_blob_note,
    create_photo,
    delete_note as delete_blob_note,
    delete_photo,
    list_notes as list_blob_notes,
    list_photos as list_blob_photos,
)

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024

BASE_DIR = Path(__file__).resolve().parent
README_FILE = BASE_DIR / "README.md"
LEGACY_NOTES_FILE = BASE_DIR / "classroom_release_notes.md"

ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}


def is_allowed_image(filename: str) -> bool:
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    return ext in ALLOWED_IMAGE_EXTENSIONS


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
        photos = list_blob_photos()
    except Exception:
        photos = []
        status = "storage-error"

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

    try:
        create_photo(uploader, caption, file)
    except Exception:
        return redirect(url_for("gallery", status="upload-error"))

    return redirect(url_for("gallery", status="uploaded"))


@app.route("/gallery/delete/<photo_id>", methods=["POST"])
def gallery_delete(photo_id: str):
    try:
        delete_photo(photo_id)
    except BlobNotFoundError:
        return redirect(url_for("gallery", status="photo-not-found"))
    except Exception:
        return redirect(url_for("gallery", status="delete-error"))

    return redirect(url_for("gallery", status="deleted"))


@app.route("/api/notes", methods=["GET"])
def list_notes():
    try:
        notes = list_blob_notes()
    except Exception as exc:
        return jsonify({"error": f"Errore storage: {exc}"}), 500

    return jsonify(notes)


@app.route("/api/notes/random", methods=["GET"])
def random_notes():
    raw_limit = request.args.get("limit", "8")
    try:
        limit = max(1, min(int(raw_limit), 20))
    except ValueError:
        limit = 8

    try:
        notes = list_blob_notes()
    except Exception as exc:
        return jsonify({"error": f"Errore storage: {exc}"}), 500

    if len(notes) > limit:
        from random import sample

        notes = sample(notes, limit)

    return jsonify(notes)


@app.route("/api/photos/random", methods=["GET"])
def random_photos():
    raw_limit = request.args.get("limit", "8")
    try:
        limit = max(1, min(int(raw_limit), 20))
    except ValueError:
        limit = 8

    try:
        photos = list_blob_photos()
    except Exception as exc:
        return jsonify({"error": f"Errore storage: {exc}"}), 500

    if len(photos) > limit:
        from random import sample

        photos = sample(photos, limit)

    return jsonify(photos)


@app.route("/api/notes", methods=["POST"])
def create_note():
    payload = request.get_json(silent=True) or {}
    author = str(payload.get("author", "")).strip()[:30] or "Anonimo"
    message = str(payload.get("message", "")).strip()[:280]

    if not message:
        return jsonify({"error": "Messaggio obbligatorio"}), 400

    try:
        note = create_blob_note(author, message)
    except Exception as exc:
        return jsonify({"error": f"Errore storage: {exc}"}), 500

    return jsonify(note), 201


@app.route("/api/notes/<note_id>", methods=["DELETE"])
def delete_note(note_id: str):
    try:
        delete_blob_note(note_id)
    except BlobNotFoundError:
        return jsonify({"error": "Nota non trovata"}), 404
    except Exception as exc:
        return jsonify({"error": f"Errore storage: {exc}"}), 500

    return jsonify({"status": "deleted", "id": note_id})


@app.route("/health")
def health():
    return {"status": "ok", **blob_health()}


if __name__ == "__main__":
    app.run()
