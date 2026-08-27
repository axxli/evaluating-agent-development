import hashlib
import json
import subprocess
from pathlib import Path


def _git(workspace, *args):
    result = subprocess.run(
        ["git", "-C", str(workspace), *args],
        text=True,
        capture_output=True,
        check=False,
    )
    if result.returncode != 0:
        return None
    # Preserve porcelain status' two leading columns; only remove line endings.
    return result.stdout.rstrip("\r\n")


def capture_workspace(workspace):
    workspace = Path(workspace).resolve()
    if not workspace.exists() or not workspace.is_dir():
        raise ValueError(f"workspace does not exist or is not a directory: {workspace}")
    root = _git(workspace, "rev-parse", "--show-toplevel")
    if root is None:
        snapshot = {
            "workspace": str(workspace),
            "git_available": False,
            "root": str(workspace),
            "branch": None,
            "head": None,
            "dirty_paths": [],
            "diff_stat": None,
        }
    else:
        status = _git(workspace, "status", "--porcelain=v1", "-uall") or ""
        dirty_paths = []
        for line in status.splitlines():
            path = line[3:]
            if " -> " in path:
                path = path.split(" -> ", 1)[1]
            dirty_paths.append(path)
        snapshot = {
            "workspace": str(workspace),
            "git_available": True,
            "root": root,
            "branch": _git(workspace, "branch", "--show-current") or None,
            "head": _git(workspace, "rev-parse", "HEAD"),
            "dirty_paths": sorted(dirty_paths),
            "diff_stat": _git(workspace, "diff", "--stat", "--", ".") or "",
        }
    canonical = json.dumps(snapshot, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    snapshot["snapshot_hash"] = hashlib.sha256(canonical.encode()).hexdigest()
    return snapshot
