from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path


DEFAULT_DUMP_DIR = Path(__file__).resolve().parent / "sample_dumps"

TERMS = {
    "ttir": ["tt.func", "tt.get_program_id", "tt.load", "tt.store"],
    "ttgir": ["ttg.", "#blocked", "tt.load", "tt.store", "shared", "memdesc"],
    "llir": ["llvm.", "llvm.func", "llvm.load", "llvm.store", "nvvm.", "rocdl."],
    "ptx": [".entry", "ld.global", "st.global", "bar.sync"],
    "amdgcn": ["amdgpu_kernel", "global_load", "global_store", "s_barrier"],
}


def stage_of(path: Path) -> str | None:
    name = path.name
    for stage in ["ttgir", "ttir", "llir", "ptx", "amdgcn", "hsaco", "cubin"]:
        if name.endswith(f".{stage}") or f".{stage}." in name or name.endswith(f".{stage}.mlir"):
            return stage
    return None


def scan_dump_dir(dump_dir: Path) -> dict[str, Counter[str]]:
    result: dict[str, Counter[str]] = {}
    for path in sorted(dump_dir.rglob("*")):
        if not path.is_file():
            continue
        stage = stage_of(path)
        if stage is None or stage in {"hsaco", "cubin"}:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        counter = result.setdefault(stage, Counter())
        counter["files"] += 1
        for term in TERMS.get(stage, []):
            counter[term] += text.count(term)
    return result


def render(summary: dict[str, Counter[str]]) -> str:
    lines = [
        "| Stage | Files | Interesting signals |",
        "| --- | ---: | --- |",
    ]
    for stage in ["ttir", "ttgir", "llir", "ptx", "amdgcn"]:
        if stage not in summary:
            continue
        counter = summary[stage]
        signals = []
        for term in TERMS.get(stage, []):
            count = counter.get(term, 0)
            if count:
                signals.append(f"`{term}` x{count}")
        lines.append(f"| `{stage}` | {counter['files']} | {', '.join(signals) or '-'} |")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dump-dir", type=Path, default=DEFAULT_DUMP_DIR)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    summary = scan_dump_dir(args.dump_dir)
    if args.check:
        assert summary["ttir"]["tt.load"] > 0
        assert summary["ttir"]["tt.store"] > 0
        assert summary["ttgir"]["#blocked"] > 0
        assert summary["llir"]["llvm."] > 0
        assert summary["ptx"]["ld.global"] > 0
        print("ir_lens sample check passed")
        return 0

    print(f"Dump dir: {args.dump_dir}")
    print(render(summary))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
