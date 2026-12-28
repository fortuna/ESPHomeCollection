# Copyright 2026 Vinicius Fortuna
# SPDX-License-Identifier: Apache-2.0

"""Select ESPHome demos from the changes in a GitHub PR merge commit."""

import json
import os
import re
import subprocess
from pathlib import Path


def changed_files(base):
    # Show both sides of moves, including moves between board directories.
    diff = subprocess.check_output(
        ["git", "diff", "--name-only", "--no-renames", "-z", base, "HEAD", "--"]
    )
    return [Path(os.fsdecode(name)) for name in diff.split(b"\0") if name]


def affected_boards(boards, changes):
    if changes is None:
        return boards  # Push to main.

    affected = set()
    for path in changes:
        if path.suffix.lower() in {".md", ".rst", ".pdf"} or path.parts[0] == "docs":
            continue
        if len(path.parts) < 3 or path.parts[0] != "boards":
            return boards  # Workflow, tooling or other shared input.
        board = path.parts[1]
        if path.parts[2] == "docs" or path.name in {"schematics.png", "pinout.png"}:
            continue
        if board not in boards:
            return boards  # Unknown directory or removed demo.
        affected.add(board)
    return affected


def compile_matrix(boards, selected):
    # BOX-3 takes about as long as several other demos. Split the rest before
    # filtering so a board uses the same compiler cache on PRs and main.
    box = "esp32-s3-box-3"
    others = sorted(boards - {box})
    groups = {"box-3": [box], "a": others[::2], "b": others[1::2]}
    jobs = []
    for group, members in groups.items():
        demos = [f"boards/{b}/demo.yaml" for b in members if b in selected]
        if demos:
            jobs.append({"group": group, "demos": " ".join(demos)})
    return jobs


if __name__ == "__main__":
    boards = {path.parent.name for path in Path("boards").glob("*/demo.yaml")}
    # Workflow outputs use a single space-separated list of paths.
    for board in boards:
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", board):
            raise ValueError(f"Invalid board slug: {board!r}")
    base = os.environ.get("PR_BASE")
    selected = affected_boards(boards, changed_files(base) if base else None)
    print(json.dumps(compile_matrix(boards, selected)))
