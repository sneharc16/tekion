"""One bounded inference process. No user command strings or shell execution."""

import contextlib
import json
import sys
from pathlib import Path

if __name__ == "__main__":
    job = json.loads(sys.stdin.read())
    with contextlib.redirect_stdout(sys.stderr):
        from .pipeline import analyze_bytes

        result = analyze_bytes(Path(job["path"]).read_bytes(), job.get("tasks"))
    print(json.dumps(result, allow_nan=False))
