import uuid
from datetime import datetime
from typing import Any

from supabase import Client
from app.config import settings


def generate_storage_path(
    tenant_id: str, os_id: str, tipo: str, filename: str | None = None
) -> str:
    ext = filename.split(".")[-1] if filename else "jpg"
    timestamp = datetime.utcnow().strftime("%Y%m%d%H%M%S")
    unique_id = str(uuid.uuid4())[:8]
    return f"{tenant_id}/os/{os_id}/{tipo}/{timestamp}_{unique_id}.{ext}"


async def upload_foto(
    supabase: Client,
    bucket: str,
    path: str,
    file_bytes: bytes,
    content_type: str = "image/jpeg",
) -> str:
    result = await supabase.storage.from_(bucket).upload(
        path, file_bytes, {"contentType": content_type, "upsert": True}
    )
    if result.error:
        raise Exception(f"Upload failed: {result.error.message}")

    public_url = supabase.storage.from_(bucket).get_public_url(path)
    return public_url


async def delete_foto(supabase: Client, bucket: str, path: str) -> None:
    result = await supabase.storage.from_(bucket).remove([path])
    if result.error:
        raise Exception(f"Delete failed: {result.error.message}")
