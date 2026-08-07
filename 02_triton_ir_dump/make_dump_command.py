from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lablib import FLAGTREE_ROOT, LEARN_ROOT


KERNELS = {
    "vector_add": "python/tutorials/01-vector-add.py --only_unit_test",
    "matmul": "python/tutorials/03-matrix-multiplication.py --only_unit_test",
}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--kernel", choices=sorted(KERNELS), default="vector_add")
    parser.add_argument("--dump-dir", type=Path, default=LEARN_ROOT / "02_triton_ir_dump" / "real_dumps")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    tutorial = FLAGTREE_ROOT / KERNELS[args.kernel].split()[0]
    if args.check:
        assert tutorial.exists(), f"Missing tutorial: {tutorial}"
        print("make_dump_command check passed")
        return 0

    command = (
        f"cd {FLAGTREE_ROOT}\n"
        f"TRITON_ALWAYS_COMPILE=1 TRITON_KERNEL_DUMP=1 "
        f"TRITON_DUMP_DIR={args.dump_dir} "
        f"python3 {KERNELS[args.kernel]}\n"
        f"python3 {LEARN_ROOT / '02_triton_ir_dump' / 'ir_lens.py'} --dump-dir {args.dump_dir}"
    )
    print(command)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
