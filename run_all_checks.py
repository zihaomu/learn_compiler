from __future__ import annotations

import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent

CHECKS = [
    ("01 mental model", ROOT / "01_mental_model" / "tiny_compiler.py"),
    ("01 kernel mapping", ROOT / "01_mental_model" / "kernel_mapping.py"),
    ("02 IR lens samples", ROOT / "02_triton_ir_dump" / "ir_lens.py"),
    ("03 FlagTree pipeline probe", ROOT / "03_pipeline_reading" / "inspect_pipeline.py"),
    ("04 toy MLIR pass", ROOT / "04_mlir_dialect_pass" / "toy_mlir_pass.py"),
    ("05 TileIR pipeline probe", ROOT / "05_tle_tileir" / "tileir_pipeline_probe.py"),
    ("06 MyIR prototype", ROOT / "06_myir_integration" / "run_demo.py"),
]


def main() -> int:
    failures: list[tuple[str, int]] = []
    for name, script in CHECKS:
        print(f"\n== {name} ==")
        proc = subprocess.run(
            [sys.executable, str(script), "--check"],
            cwd=ROOT,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
        )
        print(proc.stdout.rstrip())
        if proc.returncode != 0:
            failures.append((name, proc.returncode))

    if failures:
        print("\nFailed checks:")
        for name, code in failures:
            print(f"- {name}: exit {code}")
        return 1

    print("\nAll learning lab checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
