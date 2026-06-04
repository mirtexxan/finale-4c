from __future__ import annotations

import json
import mimetypes
import os
import uuid
from datetime import datetime
from typing import Any

from dotenv import load_dotenv
from vercel.blob import BlobClient
from vercel.blob.errors import BlobError, BlobNotFoundError

load_dotenv()

BLOB_ROOT = "classroom-final"
NOTES_PREFIX = f"{BLOB_ROOT}/notes"
PHOTOS_PREFIX = f"{BLOB_ROOT}/photos"
IMAGES_PREFIX = f"{BLOB_ROOT}/images"
METADATA_ACCESS = os.getenv("BLOB_METADATA_ACCESS", "public").strip().lower()

class BlobStorageError(RuntimeError):
    pass


def _blob_token() -> str:
    token = os.getenv("BLOB_READ_WRITE_TOKEN") or os.getenv("VERCEL_BLOB_READ_WRITE_TOKEN")
    if not token:
        raise BlobStorageError(
            "Vercel Blob token missing. Set BLOB_READ_WRITE_TOKEN or VERCEL_BLOB_READ_WRITE_TOKEN."
        )
    return token


def _blob_client() -> BlobClient:
    return BlobClient(_blob_token())


def _now_payload() -> tuple[str, str]:
    now = datetime.now().astimezone()
    return now.strftime("%d/%m/%Y %H:%M"), now.isoformat(timespec="seconds")


def _json_body(payload: dict[str, Any]) -> bytes:
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def _parse_json_blob(url: str) -> dict[str, Any]:
    blob = _blob_client().get(url, access=METADATA_ACCESS)
    return json.loads(bytes(blob).decode("utf-8"))


def _list_blob_urls(prefix: str) -> list[str]:
    urls: list[str] = []
    cursor: str | None = None

    while True:
        page = _blob_client().list_objects(prefix=prefix, cursor=cursor, limit=1000)
        urls.extend(item.url for item in page.blobs)
        if not page.has_more:
            break
        cursor = page.cursor
        if not cursor:
            break

    return urls


def _guess_content_type(filename: str) -> str:
    guessed, _ = mimetypes.guess_type(filename)
    return guessed or "application/octet-stream"


def _unique_id() -> str:
    return uuid.uuid4().hex


def note_blob_path(note_id: str) -> str:
    return f"{NOTES_PREFIX}/{note_id}.json"


def photo_blob_path(photo_id: str) -> str:
    return f"{PHOTOS_PREFIX}/{photo_id}.json"


def image_blob_path(photo_id: str, filename: str) -> str:
    suffix = filename.rsplit(".", 1)[-1].lower() if "." in filename else "bin"
    return f"{IMAGES_PREFIX}/{photo_id}.{suffix}"


def list_notes() -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for url in _list_blob_urls(f"{NOTES_PREFIX}/"):
        try:
            records.append(_parse_json_blob(url))
        except (BlobError, json.JSONDecodeError):
            continue

    records.sort(key=lambda item: item.get("created_at_iso", ""), reverse=True)
    return records


def create_note(author: str, message: str) -> dict[str, Any]:
    note_id = _unique_id()
    created_at, created_at_iso = _now_payload()
    record = {
        "id": note_id,
        "author": author,
        "message": message,
        "created_at": created_at,
        "created_at_iso": created_at_iso,
    }

    _blob_client().put(
        note_blob_path(note_id),
        _json_body(record),
        access=METADATA_ACCESS,
        content_type="application/json",
    )
    return record


def delete_note(note_id: str) -> None:
    client = _blob_client()
    client.head(note_blob_path(note_id))
    client.delete(note_blob_path(note_id))


def list_photos() -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for url in _list_blob_urls(f"{PHOTOS_PREFIX}/"):
        try:
            records.append(_parse_json_blob(url))
        except (BlobError, json.JSONDecodeError):
            continue

    records.sort(key=lambda item: item.get("created_at_iso", ""), reverse=True)
    return records


def create_photo(uploader: str, caption: str, photo_file) -> dict[str, Any]:
    photo_id = _unique_id()
    created_at, created_at_iso = _now_payload()

    original_name = photo_file.filename or f"photo-{photo_id}.jpg"
    asset_path = image_blob_path(photo_id, original_name)
    content_type = getattr(photo_file, "content_type", None) or _guess_content_type(original_name)
    photo_bytes = photo_file.read()

    client = _blob_client()
    asset = client.put(
        asset_path,
        photo_bytes,
        access="public",
        content_type=content_type,
        add_random_suffix=False,
    )

    record = {
        "id": photo_id,
        "uploader": uploader,
        "caption": caption,
        "filename": original_name,
        "content_type": content_type,
        "image_path": asset.pathname,
        "image_url": asset.url,
        "download_url": asset.download_url,
        "created_at": created_at,
        "created_at_iso": created_at_iso,
    }

    try:
        client.put(
            photo_blob_path(photo_id),
            _json_body(record),
            access=METADATA_ACCESS,
            content_type="application/json",
        )
    except BlobError as exc:
        try:
            client.delete(asset.url)
        except BlobError:
            pass
        raise BlobStorageError(str(exc)) from exc

    return record


def delete_photo(photo_id: str) -> None:
    metadata = _parse_json_blob(photo_blob_path(photo_id))
    paths_to_delete = [photo_blob_path(photo_id)]
    image_path = metadata.get("image_path")
    image_url = metadata.get("image_url")

    if image_path:
        paths_to_delete.append(str(image_path))
    elif image_url:
        paths_to_delete.append(str(image_url))

    _blob_client().delete(paths_to_delete)


def blob_health() -> dict[str, str]:
    return {
        "storage": "vercel-blob",
        "notes_prefix": NOTES_PREFIX,
        "photos_prefix": PHOTOS_PREFIX,
        "images_prefix": IMAGES_PREFIX,
        "metadata_access": METADATA_ACCESS,
    }
