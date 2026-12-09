import io

import pytest
from PIL import Image
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

from apps.api.app.adapters import files
from apps.api.app.store import get, put
from scripts.migrate_uploads import backfill


def test_legacy_backfill_survives_move_and_is_idempotent(tmp_path, monkeypatch):
    from pathlib import Path

    monkeypatch.setenv("UPLOAD_ROOT", str(tmp_path))
    database = create_engine("sqlite:///" + str(tmp_path / "db"))
    ddl = Path(__file__).parents[1] / "migrations/004_attachment_images.sql"
    image_id = "a" * 64
    with database.begin() as connection:
        connection.execute(text(ddl.read_text()))
        connection.execute(
            text(
                "CREATE TABLE records (kind TEXT, id TEXT, dealer TEXT, payload TEXT, PRIMARY KEY(kind,id,dealer))"
            )
        )
    with Session(database) as session, session.begin():
        put(session, "attachment", image_id, {"id": image_id}, "a")
    assert backfill(database)["missing"] == 1
    Image.new("RGB", (16, 16)).save(files.legacy_path(image_id))
    original = files.legacy_path(image_id).read_bytes()
    assert backfill(database) == {"copied": 1, "already_stored": 0, "missing": 0}
    monkeypatch.setenv("UPLOAD_ROOT", str(tmp_path / "new-host"))
    assert backfill(database)["already_stored"] == 1
    with Session(database) as session:
        metadata = get(session, "attachment", image_id, "a")
        assert files.read(session, "a", metadata) == original
        with pytest.raises(FileNotFoundError):
            files.read(session, "b", metadata)
        with files.analysis_path(original) as path:
            assert Image.open(io.BytesIO(path.read_bytes())).size == (16, 16)
        assert not path.exists()
    database.dispose()


def test_new_api_process_reads_and_analyzes_uploaded_evidence(tmp_path):
    import os
    import subprocess
    import sys

    from apps.api.app.adapters.vision import inprocess_ready

    installed = inprocess_ready()
    env = dict(
        os.environ,
        DATABASE_URL=(
            os.environ["DATABASE_URL"]
            if os.getenv("TEST_DATABASE_URL")
            else "sqlite:///" + str(tmp_path / "shared.db")
        ),
        DEMO_MODE="true",
        VISION_PROVIDER="inprocess" if installed else "none",
        VISION_TIMEOUT_S="60",
    )
    login = """
from fastapi.testclient import TestClient
from api.index import app
from pathlib import Path
import sys
c = TestClient(app)
c.post('/api/session', json={'role': 'technician'}).raise_for_status()
"""
    upload = """
photo = Path('data/seed/sample-health.png').read_bytes()
response = c.post('/api/uploads', files={'file': ('sample.png', photo, 'image/png')})
response.raise_for_status()
print(response.json()['id'])
"""
    image_id = subprocess.check_output(
        [sys.executable, "-c", login + upload],
        env=dict(env, UPLOAD_ROOT=str(tmp_path / "host1")),
        text=True,
    ).strip()
    analyze = """
url = '/api/attachments/' + sys.argv[1]
photo = c.get(url)
photo.raise_for_status()
assert photo.content.startswith(bytes.fromhex('ffd8'))
response = c.post(url + '/extract')
response.raise_for_status()
proposal = response.json()
if sys.argv[2] == 'inprocess':
    assert (proposal['measurement'], proposal['value']) == ('health', 92), proposal
else:
    assert proposal['status'] == 'unavailable'
"""
    subprocess.run(
        [sys.executable, "-c", login + analyze, image_id, env["VISION_PROVIDER"]],
        env=dict(env, UPLOAD_ROOT=str(tmp_path / "host2")),
        check=True,
    )
