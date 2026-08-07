from __future__ import annotations

import argparse
import re
from pathlib import Path


HERE = Path(__file__).resolve().parent
INPUT = HERE / "tests" / "mini_ttir.mlir"
EXPECTED = HERE / "tests" / "mini_ttir.expected.mlir"


def annotate_load(line: str) -> str:
    if " = tt.load " not in line or "{learn.annotated" in line:
        return line
    before, sep, after = line.partition(" : ")
    if not sep:
        return line
    return f"{before} {{learn.annotated = true}} : {after}"


def rewrite_add_zero(line: str, zero_values: set[str]) -> str:
    match = re.match(r"(\s*)(%[\w]+)\s*=\s*tt\.addf\s+(%[\w]+),\s*(%[\w]+)\s*:\s*(.+)", line)
    if not match:
        return line
    indent, result, lhs, rhs, typ = match.groups()
    if rhs in zero_values:
        return f'{indent}{result} = toy.alias {lhs} {{learn.folded = "add_zero"}} : {typ}'
    if lhs in zero_values:
        return f'{indent}{result} = toy.alias {rhs} {{learn.folded = "add_zero"}} : {typ}'
    return line


def run_pass(text: str) -> str:
    zero_values: set[str] = set()
    lines: list[str] = []
    for line in text.splitlines():
        zero_match = re.match(r"\s*(%[\w]+)\s*=\s*arith\.constant\s+dense<0\.0>", line)
        if zero_match:
            zero_values.add(zero_match.group(1))
        line = annotate_load(line)
        line = rewrite_add_zero(line, zero_values)
        lines.append(line)
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=INPUT)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    output = run_pass(args.input.read_text(encoding="utf-8"))

    if args.check:
        expected = EXPECTED.read_text(encoding="utf-8")
        assert output == expected
        assert "{learn.annotated = true}" in output
        assert "toy.alias" in output
        print("toy_mlir_pass check passed")
        return 0

    print(output, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
