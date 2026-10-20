"""One timeout, process-tree cleanup and execution-evidence implementation."""

from __future__ import annotations

from datetime import datetime, timezone
import json
import os
from pathlib import Path
import signal
import subprocess
import time

from .common import generated_dir, safe_path, sha256


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def run_command(root: Path, name: str, argv: list[str], *, env: dict | None = None, timeout: int = 1800, cwd: Path | None = None) -> dict:
    generated_dir(root, "build")
    log = safe_path(root, f"build/evidence/{name}.log")
    log.parent.mkdir(parents=True, exist_ok=True)
    start = utc_now()
    tick = time.monotonic()
    print("Running:", json.dumps(argv), flush=True)
    code = 1
    with log.open("w", encoding="utf-8") as stream:
        try:
            process = subprocess.Popen(argv, cwd=cwd or root, env=env, stdout=stream, stderr=subprocess.STDOUT,
                                       start_new_session=os.name != "nt",
                                       creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if os.name == "nt" else 0)
            try:
                code = process.wait(timeout=timeout)
            except (subprocess.TimeoutExpired, KeyboardInterrupt) as interruption:
                # Configured commands run through Bash. Kill their descendants
                # too, before releasing the output lock or starting another run.
                if os.name == "nt":
                    try:
                        subprocess.run(["taskkill", "/F", "/T", "/PID", str(process.pid)],
                                       stdout=stream, stderr=subprocess.STDOUT, timeout=30, check=False)
                    finally:
                        if process.poll() is None:
                            process.kill()
                        process.wait(timeout=30)
                else:
                    try:
                        os.killpg(process.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                process.wait(timeout=30)
                if isinstance(interruption, KeyboardInterrupt):
                    stream.write("\nINTERRUPTED by user\n")
                    raise
                stream.write(f"\nTIMEOUT after {timeout} seconds\n")
                code = 124
        except OSError as error:
            stream.write(f"\nEXECUTION ERROR: {error}\n")
            code = 127
    return {"name": name, "command": argv, "exit_code": code, "started_at": start, "finished_at": utc_now(), "duration_seconds": round(time.monotonic() - tick, 3), "log": log.relative_to(root).as_posix(), "log_sha256": sha256(log)}
