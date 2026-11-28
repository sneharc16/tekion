"""Private vision inference service; authenticated requests, no automatic downloads."""

import json
import os
import tempfile
from pathlib import Path
from fastapi import FastAPI, Request, HTTPException
from starlette.concurrency import run_in_threadpool
from apps.api.app.ml.signing import authenticated
from apps.api.app.adapters.vision import inprocess
from .pipeline import healthz, validate_image

app = FastAPI(title="VoltLens team vision service")


@app.get("/healthz")
def health():
    return healthz()


@app.post("/v1/analyze")
async def analyze(request: Request):
    data = bytearray()
    async for chunk in request.stream():
        data.extend(chunk)
        if len(data) > 9 * 1024 * 1024:
            raise HTTPException(413, "Image request too large")
    body = bytes(data)
    if not authenticated(
        os.getenv("VISION_SERVICE_SECRET", ""),
        request.headers.get("X-VV-Timestamp"),
        request.headers.get("X-VV-Signature"),
        body,
    ):
        raise HTTPException(401, "Invalid vision request signature")
    request._body = body
    try:
        form = await request.form(max_files=1, max_fields=1)
        upload = form.get("image")
        options = json.loads(form.get("options", "{}"))
        if not isinstance(options, dict) or set(options.get("tasks", [])) - {
            "quality",
            "scene",
            "ocr",
            "fields",
            "vin",
            "odometer",
            "lamps",
        }:
            raise ValueError()
        content = await upload.read(8 * 1024 * 1024 + 1)
        if len(content) > 8 * 1024 * 1024:
            raise HTTPException(413, "Image must be under 8 MB")
        validate_image(content)
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(422, "Upload a readable image and valid task options") from None
    # One killable worker bounds all tasks together; no unbounded worker thread remains after timeout.
    with tempfile.TemporaryDirectory(prefix="voltlens-") as directory:
        path = Path(directory) / "image.jpg"
        path.write_bytes(content)
        try:
            result = await run_in_threadpool(inprocess, path, options.get("tasks"))
        except Exception:
            raise HTTPException(
                503, "Vision unavailable; manual review remains available"
            ) from None
    result["provider"] = "service"
    return result
