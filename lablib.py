from __future__ import annotations

import os
import re
from pathlib import Path


LEARN_ROOT = Path(__file__).resolve().parent
WORKSPACE_ROOT = LEARN_ROOT.parent
FLAGTREE_ROOT = Path(
    os.environ.get("FLAGTREE_ROOT", str(WORKSPACE_ROOT / "FlagTree_workspace" / "FlagTree"))
).resolve()


def source_path(*parts: str) -> Path:
    return FLAGTREE_ROOT.joinpath(*parts)


def read_required(path: Path) -> str:
    if not path.exists():
        raise FileNotFoundError(f"Required file does not exist: {path}")
    return path.read_text(encoding="utf-8", errors="replace")


def unique_in_order(items: list[str]) -> list[str]:
    seen: set[str] = set()
    ordered: list[str] = []
    for item in items:
        if item not in seen:
            seen.add(item)
            ordered.append(item)
    return ordered


def extract_stage_names(source: str) -> list[str]:
    return unique_in_order(re.findall(r'stages\["([^"]+)"\]\s*=', source))


def find_line(path: Path, needle: str) -> int | None:
    for line_no, line in enumerate(read_required(path).splitlines(), start=1):
        if needle in line:
            return line_no
    return None


def status(ok: bool, message: str) -> str:
    return ("[OK] " if ok else "[FAIL] ") + message


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)
