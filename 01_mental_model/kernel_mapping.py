from __future__ import annotations

import argparse
from dataclasses import dataclass


@dataclass(frozen=True)
class MappingRow:
    kernel_concept: str
    triton_surface: str
    ir_signal: str
    backend_question: str


ROWS = [
    MappingRow(
        "kernel instance / block",
        "tl.program_id(axis)",
        "tt.get_program_id or equivalent SPMD op",
        "How is program_id mapped to blockIdx/workgroup id?",
    ),
    MappingRow(
        "vector lane inside one program",
        "tl.arange(0, BLOCK)",
        "ranked tensor/vector value such as tensor<1024xi32>",
        "What is the lane layout after TTIR converts to TTGIR?",
    ),
    MappingRow(
        "global memory read",
        "tl.load(ptr + offsets, mask)",
        "tt.load before lowering, then backend-specific load",
        "Does it become ld.global, buffer_load, DMA, or vendor load?",
    ),
    MappingRow(
        "global memory write",
        "tl.store(ptr + offsets, value, mask)",
        "tt.store before lowering, then backend-specific store",
        "What ABI passes pointer arguments and masks to the device code?",
    ),
    MappingRow(
        "shared/local memory",
        "TritonGPU allocation or TLE local pointer",
        "memory space, memdesc, shared allocation pass",
        "Which pass computes shared memory size and layout?",
    ),
    MappingRow(
        "barrier / synchronization",
        "tl.debug_barrier(), TLE barrier, pipeline barrier",
        "sync op in TTGIR/TLE, later lowered to backend primitive",
        "Is the target using named barriers, LDS barriers, or a fallback?",
    ),
    MappingRow(
        "matrix core operation",
        "tl.dot",
        "tt.dot, then accelerate-matmul / mma lowering",
        "Does this target use MMA, WGMMA, MFMA, or scalar fallback?",
    ),
]


def render_markdown() -> str:
    lines = [
        "| Kernel concept | Triton surface | IR signal | Backend question |",
        "| --- | --- | --- | --- |",
    ]
    for row in ROWS:
        lines.append(
            f"| {row.kernel_concept} | `{row.triton_surface}` | `{row.ir_signal}` | {row.backend_question} |"
        )
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    if args.check:
        concepts = {row.kernel_concept for row in ROWS}
        assert "global memory read" in concepts
        assert "shared/local memory" in concepts
        assert "matrix core operation" in concepts
        assert any("TTGIR" in row.ir_signal or "TTGIR" in row.backend_question for row in ROWS)
        print("kernel_mapping check passed")
        return 0

    print(render_markdown())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
