from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lablib import extract_stage_names, read_required, source_path


FILES = {
    "compiler": source_path("third_party", "tileir", "backend", "compiler.py"),
    "router": source_path("third_party", "tileir", "backend", "router.py"),
    "extend_core": source_path("third_party", "tileir", "backend", "extend_core.py"),
    "pybind": source_path("third_party", "tileir", "triton_tileir.cc"),
    "lowering_pass": source_path(
        "third_party",
        "tileir",
        "lib",
        "TritonToTileIR",
        "TritonToTileIRPass.cpp",
    ),
}


def collect() -> dict[str, object]:
    compiler = read_required(FILES["compiler"])
    passes = re.findall(r"tileir\.passes\.add_([a-zA-Z0-9_]+)\(", compiler)
    return {
        "stages": extract_stage_names(compiler),
        "tileir_pass_calls": passes,
        "has_route_target": "def route_target" in compiler,
        "has_language_extension": "def get_language_extension" in compiler,
        "router_mentions_pick_target": "pick_target_for_kernel" in read_required(FILES["router"]),
        "extend_core_mentions_semantic": "semantic" in read_required(FILES["extend_core"]).lower(),
        "pybind_mentions_tileir": "tileir" in read_required(FILES["pybind"]).lower(),
        "lowering_pass_mentions_triton_to_tileir": "TritonToTileIR" in read_required(FILES["lowering_pass"]),
    }


def render(data: dict[str, object]) -> str:
    lines = [
        f"TileIR stages: {' -> '.join(data['stages'])}",
        "",
        "TileIR pass calls from backend/compiler.py:",
    ]
    for name in data["tileir_pass_calls"]:
        lines.append(f"- tileir.passes.add_{name}()")
    lines.extend(
        [
            "",
            "Integration signals:",
            f"- route_target hook: {data['has_route_target']}",
            f"- language extension hook: {data['has_language_extension']}",
            f"- router.py picks target: {data['router_mentions_pick_target']}",
            f"- extend_core.py references semantic behavior: {data['extend_core_mentions_semantic']}",
            f"- triton_tileir.cc exposes pybind glue: {data['pybind_mentions_tileir']}",
            f"- TritonToTileIR pass exists: {data['lowering_pass_mentions_triton_to_tileir']}",
        ]
    )
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    data = collect()
    if args.check:
        assert data["stages"] == ["ttir", "tileir", "cubin"]
        assert "triton_to_cudatile" in data["tileir_pass_calls"]
        assert "auto_gen_memtoken" in data["tileir_pass_calls"]
        assert data["has_route_target"]
        assert data["has_language_extension"]
        assert data["lowering_pass_mentions_triton_to_tileir"]
        print("tileir_pipeline_probe check passed")
        return 0

    print(render(data))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
