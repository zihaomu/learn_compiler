from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lablib import extract_stage_names, find_line, read_required, source_path


BACKENDS = {
    "nvidia": source_path("third_party", "nvidia", "backend", "compiler.py"),
    "amd": source_path("third_party", "amd", "backend", "compiler.py"),
    "tileir": source_path("third_party", "tileir", "backend", "compiler.py"),
}

COMPILE_FLOW_NEEDLES = [
    "backend = make_backend(target)",
    "stages = dict()",
    "backend.add_stages(stages",
    "for ext, compile_ir",
    "metadata_group[metadata_filename]",
]


def backend_info(path: Path) -> dict[str, object]:
    source = read_required(path)
    stages = extract_stage_names(source)
    binary_ext_match = re.search(r'self\.binary_ext\s*=\s*"([^"]+)"', source)
    return {
        "path": str(path),
        "stages": stages,
        "binary_ext": binary_ext_match.group(1) if binary_ext_match else None,
    }


def compile_flow_lines() -> list[dict[str, object]]:
    compiler_py = source_path("python", "triton", "compiler", "compiler.py")
    return [
        {
            "needle": needle,
            "line": find_line(compiler_py, needle),
        }
        for needle in COMPILE_FLOW_NEEDLES
    ]


def render_markdown(data: dict[str, dict[str, object]]) -> str:
    lines = [
        "| Backend | Stages | Binary ext | Source |",
        "| --- | --- | --- | --- |",
    ]
    for name, info in data.items():
        stages = " -> ".join(info["stages"])
        lines.append(f"| `{name}` | `{stages}` | `{info['binary_ext']}` | `{info['path']}` |")
    lines.append("")
    lines.append("Compile flow landmarks:")
    for item in compile_flow_lines():
        lines.append(f"- line {item['line']}: `{item['needle']}`")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    data = {name: backend_info(path) for name, path in BACKENDS.items()}

    if args.check:
        assert data["nvidia"]["stages"] == ["ttir", "ttgir", "llir", "ptx", "cubin"]
        assert data["amd"]["stages"] == ["ttir", "ttgir", "llir", "amdgcn", "hsaco"]
        assert data["tileir"]["stages"] == ["ttir", "tileir", "cubin"]
        assert all(item["line"] is not None for item in compile_flow_lines())
        print("inspect_pipeline check passed")
        return 0

    if args.json:
        print(json.dumps(data, indent=2, ensure_ascii=False))
    else:
        print(render_markdown(data))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
