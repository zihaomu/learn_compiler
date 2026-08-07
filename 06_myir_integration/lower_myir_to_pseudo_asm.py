from __future__ import annotations

from myir import Module, Op


def result(op: Op) -> str:
    return op.results[0] if op.results else ""


def lower_op(op: Op) -> list[str]:
    out = result(op)
    args = ", ".join(op.args)
    if op.name == "program_id":
        return [f"{out} = S_GET_PROGRAM_ID axis={op.attrs.get('axis', '0')}"]
    if op.name == "const":
        return [f"{out} = CONST {op.attrs.get('value', '?')}"]
    if op.name == "mul":
        return [f"{out} = MUL {args}"]
    if op.name == "arange":
        return [f"{out} = V_ARANGE {op.attrs.get('start', '0')}, {op.attrs.get('end', '?')}"]
    if op.name == "add":
        return [f"{out} = ADD {args}"]
    if op.name == "cmp_lt":
        return [f"{out} = V_CMP_LT {args}"]
    if op.name == "ptr_add":
        return [f"{out} = PTR_ADD {args}"]
    if op.name == "load":
        return [f"{out} = V_LOAD {args}"]
    if op.name == "store":
        return [f"V_STORE {args}"]
    return [f"; unsupported myir.{op.name} {args}"]


def lower_module(module: Module) -> str:
    lines = [f"; pseudo assembly for @{module.name}"]
    for op in module.ops:
        lines.extend(lower_op(op))
    return "\n".join(lines) + "\n"
