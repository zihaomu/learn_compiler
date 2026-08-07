from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from lower_myir_to_pseudo_asm import lower_module
from lower_ttir_to_myir import lower_file
from myir import Module


DEFAULT_INPUT = HERE / "examples" / "vector_add.ttir.mlir"
DEFAULT_OUT = HERE / "out"


def run(input_path: Path, out_dir: Path) -> tuple[Path, Path, Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    module = lower_file(input_path)
    myir_text = module.to_text()
    roundtrip = Module.from_text(myir_text)
    asm_text = lower_module(roundtrip)

    myir_path = out_dir / f"{module.name}.myir"
    asm_path = out_dir / f"{module.name}.pseudoasm"
    manifest_path = out_dir / "manifest.json"

    myir_path.write_text(myir_text, encoding="utf-8")
    asm_path.write_text(asm_text, encoding="utf-8")
    manifest_path.write_text(
        json.dumps(
            {
                "input": str(input_path),
                "myir": str(myir_path),
                "pseudoasm": str(asm_path),
                "op_count": len(module.ops),
                "ops": [op.name for op in module.ops],
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    return myir_path, asm_path, manifest_path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    myir_path, asm_path, manifest_path = run(args.input, args.out_dir)

    if args.check:
        myir = myir_path.read_text(encoding="utf-8")
        asm = asm_path.read_text(encoding="utf-8")
        assert "myir.module @vector_add" in myir
        assert "myir.load" in myir
        assert "myir.store" in myir
        assert "V_LOAD" in asm
        assert "V_STORE" in asm
        print("myir prototype check passed")
        return 0

    print(f"Wrote {myir_path}")
    print(f"Wrote {asm_path}")
    print(f"Wrote {manifest_path}")
    print("")
    print(myir_path.read_text(encoding="utf-8"))
    print(asm_path.read_text(encoding="utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
