#!/usr/bin/env python3
"""Preview seven-day cleanup in a marked lab raw-export root; never follow symlinks."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import time

MARKER = ".ops-ghv-raw-exports.json"
MARKER_CONTENT = {"project": "ops-ghv", "kind": "raw-diagnostics", "retention_days": 7}
RETENTION_SECONDS = 7 * 86400
EXCLUDED = {"reviewed", "hand-in", "handin", "submission", "retained"}
DIR_FLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
DEFAULT_ROOT = Path(__file__).resolve().parents[2] / "rehearsal-evidence/l02-upgrade/raw"


def open_root(root):
    root = Path(os.path.abspath(root))
    if root.parts[-3:] != ("rehearsal-evidence", "l02-upgrade", "raw"):
        raise ValueError("Root must end with rehearsal-evidence/l02-upgrade/raw")
    if root != root.resolve(strict=True):
        raise ValueError("Root and its ancestors must not be symlinks")
    # Open every directory component without following links, including ancestors.
    fd = os.open(root.anchor, DIR_FLAGS)
    try:
        for component in root.parts[1:]:
            child = os.open(component, DIR_FLAGS, dir_fd=fd)
            os.close(fd)
            fd = child
    except Exception:
        os.close(fd)
        raise
    try:
        marker_fd = os.open(MARKER, os.O_RDONLY | os.O_NOFOLLOW, dir_fd=fd)
        with os.fdopen(marker_fd) as f:
            if json.load(f) != MARKER_CONTENT:
                raise ValueError("Missing or incorrect lab raw-export ownership marker")
        return root, fd
    except Exception:
        os.close(fd)
        raise


def identity(info):
    return [info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns]


def scan(fd, cutoff, prefix=""):
    candidates, skipped = [], []
    for name in sorted(os.listdir(fd)):
        relative = f"{prefix}/{name}" if prefix else name
        info = os.stat(name, dir_fd=fd, follow_symlinks=False)
        if name == MARKER or name.casefold() in EXCLUDED:
            skipped.append({"path": relative, "reason": "marker_or_retained_evidence"})
        elif stat.S_ISLNK(info.st_mode):
            skipped.append({"path": relative, "reason": "symlink"})
        elif stat.S_ISDIR(info.st_mode):
            child = os.open(name, DIR_FLAGS, dir_fd=fd)
            try:
                more, rejected = scan(child, cutoff, relative)
                candidates.extend(more)
                skipped.extend(rejected)
            finally:
                os.close(child)
        elif not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            skipped.append({"path": relative, "reason": "not_single_link_regular_file"})
        elif info.st_mtime >= cutoff:
            skipped.append({"path": relative, "reason": "less_than_seven_days_since_modification"})
        else:
            candidates.append({"path": relative, "identity": identity(info)})
    return candidates, skipped


def delete_candidate(root_fd, item, cutoff):
    candidate_path = Path(item["path"])
    parts = candidate_path.parts
    if (candidate_path.is_absolute() or not parts
            or any(part in {"", ".", "..", MARKER} or part.casefold() in EXCLUDED for part in parts)):
        raise ValueError("Invalid candidate path")
    parent = os.dup(root_fd)
    try:
        for component in parts[:-1]:
            child = os.open(component, DIR_FLAGS, dir_fd=parent)
            os.close(parent)
            parent = child
        info = os.stat(parts[-1], dir_fd=parent, follow_symlinks=False)
        if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1
                or identity(info) != item["identity"] or info.st_mtime >= cutoff):
            raise ValueError(f"File changed after planning: {item['path']}")
        os.unlink(parts[-1], dir_fd=parent)
    finally:
        os.close(parent)


def run(root, apply=False, plan_id=None, now=None):
    cutoff = (time.time() if now is None else now) - RETENTION_SECONDS
    root, fd = open_root(root)
    try:
        candidates, skipped = scan(fd, cutoff)
        plan = {"root": str(root), "root_identity": identity(os.fstat(fd)),
                "retention_days": 7, "candidates": candidates}
        digest = hashlib.sha256(json.dumps(plan, sort_keys=True).encode()).hexdigest()
        if apply and (not plan_id or plan_id != digest):
            raise ValueError("Apply requires the unchanged plan_id from a reviewed preview")
        removed = []
        if apply:
            for item in candidates:
                try:
                    delete_candidate(fd, item, cutoff)
                except (ValueError, OSError) as exc:
                    return {"mode": "stopped", "plan_id": digest, **plan,
                            "removed": removed, "failed_path": item["path"], "error": str(exc),
                            "note": "Cleanup stopped; already removed files are not restored."}
                removed.append(item["path"])
        return {"mode": "applied" if apply else "preview", "plan_id": digest,
                **plan, "skipped": skipped, "removed": removed,
                "note": "mtime-based eligibility; no directories, symlink targets, reviewed evidence, "
                        "or files outside this marked raw root are deleted. No secure-erasure claim."}
    finally:
        os.close(fd)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--plan-id")
    args = parser.parse_args(argv)
    try:
        result = run(args.root, args.apply, args.plan_id)
        print(json.dumps(result, indent=2))
        if result["mode"] == "stopped":
            parser.exit(1)
    except (ValueError, KeyError, TypeError, OSError) as exc:
        parser.exit(1, f"Stopped: {exc}\n")


if __name__ == "__main__":
    main()
