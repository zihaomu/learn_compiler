from __future__ import annotations

import argparse
from dataclasses import dataclass


@dataclass(frozen=True)
class Expr:
    pass


@dataclass(frozen=True)
class Var(Expr):
    name: str


@dataclass(frozen=True)
class Const(Expr):
    value: int | float
    typ: str


@dataclass(frozen=True)
class Zero(Expr):
    elem_type: str


@dataclass(frozen=True)
class ProgramId(Expr):
    axis: int


@dataclass(frozen=True)
class Arange(Expr):
    start: int
    end: int


@dataclass(frozen=True)
class Add(Expr):
    lhs: Expr
    rhs: Expr


@dataclass(frozen=True)
class Mul(Expr):
    lhs: Expr
    rhs: Expr


@dataclass(frozen=True)
class LessThan(Expr):
    lhs: Expr
    rhs: Expr


@dataclass(frozen=True)
class PtrAdd(Expr):
    ptr: Expr
    offsets: Expr


@dataclass(frozen=True)
class Load(Expr):
    ptrs: Expr
    mask: Expr


@dataclass(frozen=True)
class Assign:
    name: str
    expr: Expr


@dataclass(frozen=True)
class Store:
    ptrs: Expr
    value: Expr
    mask: Expr


Stmt = Assign | Store


def vector_type(length: int, elem: str) -> str:
    return f"vector<{length}x{elem}>"


def mask_type(length: int) -> str:
    return f"mask<{length}>"


def vector_length(typ: str) -> int | None:
    if not typ.startswith("vector<"):
        return None
    inner = typ.removeprefix("vector<").removesuffix(">")
    length, _elem = inner.split("x", 1)
    return int(length)


def vector_elem_type(typ: str) -> str | None:
    if not typ.startswith("vector<"):
        return None
    inner = typ.removeprefix("vector<").removesuffix(">")
    _length, elem = inner.split("x", 1)
    return elem


def infer_type(expr: Expr, env: dict[str, str]) -> str:
    if isinstance(expr, Var):
        return env[expr.name]
    if isinstance(expr, Const):
        return expr.typ
    if isinstance(expr, Zero):
        return expr.elem_type
    if isinstance(expr, ProgramId):
        return "i32"
    if isinstance(expr, Arange):
        return vector_type(expr.end - expr.start, "i32")
    if isinstance(expr, (Add, Mul)):
        lhs = infer_type(expr.lhs, env)
        rhs = infer_type(expr.rhs, env)
        if lhs == rhs:
            return lhs
        if vector_length(lhs) is not None and vector_elem_type(lhs) == rhs:
            return lhs
        if vector_length(rhs) is not None and vector_elem_type(rhs) == lhs:
            return rhs
        raise TypeError(f"Cannot combine {lhs} and {rhs}")
    if isinstance(expr, LessThan):
        lhs = infer_type(expr.lhs, env)
        length = vector_length(lhs)
        return mask_type(length or 1)
    if isinstance(expr, PtrAdd):
        ptr_type = infer_type(expr.ptr, env)
        offsets_type = infer_type(expr.offsets, env)
        length = vector_length(offsets_type)
        if not ptr_type.startswith("ptr<") or length is None:
            raise TypeError(f"PtrAdd expects ptr + vector offsets, got {ptr_type} + {offsets_type}")
        elem = ptr_type.removeprefix("ptr<").removesuffix(">")
        return vector_type(length, f"ptr<{elem}>")
    if isinstance(expr, Load):
        ptrs_type = infer_type(expr.ptrs, env)
        length = vector_length(ptrs_type)
        elem = vector_elem_type(ptrs_type)
        if length is None or elem is None or not elem.startswith("ptr<"):
            raise TypeError(f"Load expects vector of pointers, got {ptrs_type}")
        mask = infer_type(expr.mask, env)
        if mask != mask_type(length):
            raise TypeError(f"Load mask mismatch: {mask}, expected {mask_type(length)}")
        return vector_type(length, elem.removeprefix("ptr<").removesuffix(">"))
    raise TypeError(f"Unknown expression: {expr!r}")


def format_expr(expr: Expr) -> str:
    if isinstance(expr, Var):
        return f"%{expr.name}"
    if isinstance(expr, Const):
        return str(expr.value)
    if isinstance(expr, Zero):
        return f"zero({expr.elem_type})"
    if isinstance(expr, ProgramId):
        return f"program_id(axis={expr.axis})"
    if isinstance(expr, Arange):
        return f"arange({expr.start}, {expr.end})"
    if isinstance(expr, Add):
        return f"({format_expr(expr.lhs)} + {format_expr(expr.rhs)})"
    if isinstance(expr, Mul):
        return f"({format_expr(expr.lhs)} * {format_expr(expr.rhs)})"
    if isinstance(expr, LessThan):
        return f"({format_expr(expr.lhs)} < {format_expr(expr.rhs)})"
    if isinstance(expr, PtrAdd):
        return f"ptr_add({format_expr(expr.ptr)}, {format_expr(expr.offsets)})"
    if isinstance(expr, Load):
        return f"load({format_expr(expr.ptrs)}, mask={format_expr(expr.mask)})"
    raise TypeError(expr)


def optimize_expr(expr: Expr) -> Expr:
    if isinstance(expr, Add):
        lhs = optimize_expr(expr.lhs)
        rhs = optimize_expr(expr.rhs)
        if isinstance(rhs, Zero):
            return lhs
        if isinstance(lhs, Zero):
            return rhs
        if isinstance(lhs, Const) and isinstance(rhs, Const):
            return Const(lhs.value + rhs.value, lhs.typ)
        return Add(lhs, rhs)
    if isinstance(expr, Mul):
        lhs = optimize_expr(expr.lhs)
        rhs = optimize_expr(expr.rhs)
        if isinstance(lhs, Const) and isinstance(rhs, Const):
            return Const(lhs.value * rhs.value, lhs.typ)
        return Mul(lhs, rhs)
    if isinstance(expr, LessThan):
        return LessThan(optimize_expr(expr.lhs), optimize_expr(expr.rhs))
    if isinstance(expr, PtrAdd):
        return PtrAdd(optimize_expr(expr.ptr), optimize_expr(expr.offsets))
    if isinstance(expr, Load):
        return Load(optimize_expr(expr.ptrs), optimize_expr(expr.mask))
    return expr


def build_vector_add_program(block_size: int = 1024) -> list[Stmt]:
    return [
        Assign("pid", ProgramId(axis=0)),
        Assign("block_start", Mul(Var("pid"), Const(block_size, "i32"))),
        Assign("offsets", Add(Var("block_start"), Arange(0, block_size))),
        Assign("mask", LessThan(Var("offsets"), Var("n_elements"))),
        Assign("x_vals", Load(PtrAdd(Var("x_ptr"), Var("offsets")), Var("mask"))),
        Assign("y_vals", Load(PtrAdd(Var("y_ptr"), Var("offsets")), Var("mask"))),
        Assign("sum_vals", Add(Add(Var("x_vals"), Var("y_vals")), Zero("f32"))),
        Store(PtrAdd(Var("out_ptr"), Var("offsets")), Var("sum_vals"), Var("mask")),
    ]


def type_program(program: list[Stmt]) -> tuple[list[str], dict[str, str]]:
    env = {
        "x_ptr": "ptr<f32>",
        "y_ptr": "ptr<f32>",
        "out_ptr": "ptr<f32>",
        "n_elements": "i32",
    }
    lines: list[str] = []
    for stmt in program:
        if isinstance(stmt, Assign):
            typ = infer_type(stmt.expr, env)
            env[stmt.name] = typ
            lines.append(f"%{stmt.name}: {typ} = {format_expr(stmt.expr)}")
        else:
            ptrs_type = infer_type(stmt.ptrs, env)
            value_type = infer_type(stmt.value, env)
            mask = infer_type(stmt.mask, env)
            lines.append(f"store {format_expr(stmt.value)}:{value_type} -> {format_expr(stmt.ptrs)}:{ptrs_type}, mask={mask}")
    return lines, env


def optimize_program(program: list[Stmt]) -> list[Stmt]:
    optimized: list[Stmt] = []
    for stmt in program:
        if isinstance(stmt, Assign):
            optimized.append(Assign(stmt.name, optimize_expr(stmt.expr)))
        else:
            optimized.append(Store(optimize_expr(stmt.ptrs), optimize_expr(stmt.value), optimize_expr(stmt.mask)))
    return optimized


def lower_program_to_pseudo_asm(program: list[Stmt]) -> list[str]:
    asm: list[str] = []
    for stmt in program:
        if isinstance(stmt, Assign):
            name = f"%{stmt.name}"
            expr = stmt.expr
            if isinstance(expr, ProgramId):
                asm.append(f"{name} = S_GET_PROGRAM_ID axis={expr.axis}")
            elif isinstance(expr, Arange):
                asm.append(f"{name} = V_ARANGE {expr.start}, {expr.end}")
            elif isinstance(expr, Add):
                asm.append(f"{name} = V_ADD {format_expr(expr.lhs)}, {format_expr(expr.rhs)}")
            elif isinstance(expr, Mul):
                asm.append(f"{name} = S_OR_V_MUL {format_expr(expr.lhs)}, {format_expr(expr.rhs)}")
            elif isinstance(expr, LessThan):
                asm.append(f"{name} = V_CMP_LT {format_expr(expr.lhs)}, {format_expr(expr.rhs)}")
            elif isinstance(expr, Load):
                asm.append(f"{name} = VLOAD {format_expr(expr.ptrs)} IF {format_expr(expr.mask)}")
            else:
                asm.append(f"{name} = MATERIALIZE {format_expr(expr)}")
        else:
            asm.append(f"VSTORE {format_expr(stmt.ptrs)}, {format_expr(stmt.value)} IF {format_expr(stmt.mask)}")
    return asm


def section(title: str, lines: list[str]) -> str:
    body = "\n".join(f"  {line}" for line in lines)
    return f"\n## {title}\n{body}"


def run(check: bool) -> None:
    ast_program = build_vector_add_program()
    typed_lines, _env = type_program(ast_program)
    optimized = optimize_program(ast_program)
    optimized_lines, _env = type_program(optimized)
    asm = lower_program_to_pseudo_asm(optimized)

    output = "\n".join(
        [
            section("AST", [repr(stmt) for stmt in ast_program]),
            section("Typed IR", typed_lines),
            section("Optimized IR", optimized_lines),
            section("Pseudo Assembly", asm),
        ]
    )

    if check:
        assert "mask<1024>" in output
        assert "zero(f32)" not in section("Optimized IR", optimized_lines)
        assert any("VLOAD" in line for line in asm)
        assert any("VSTORE" in line for line in asm)
        assert any("S_GET_PROGRAM_ID" in line for line in asm)
        print("tiny_compiler check passed")
    else:
        print(output)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    run(args.check)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
