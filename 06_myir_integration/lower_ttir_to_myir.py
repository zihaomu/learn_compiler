from __future__ import annotations

import re
from pathlib import Path

from myir import Module, Op


def result_name(line: str) -> str | None:
    match = re.match(r"\s*(%[\w_]+)\s*=", line)
    return match.group(1) if match else None


def type_after_colon(line: str) -> str:
    if " : " not in line:
        return ""
    return line.rsplit(" : ", 1)[1].strip()


def operands_after(op_name: str, line: str) -> list[str]:
    after = line.split(op_name, 1)[1]
    before_type = after.split(" : ", 1)[0]
    before_attr = before_type.split("{", 1)[0]
    before_attr = before_attr.replace("slt,", "")
    return re.findall(r"%[\w_]+", before_attr)


def parse_range_attrs(line: str) -> dict[str, str]:
    attrs = {}
    for key in ["start", "end"]:
        match = re.search(rf"{key}\s*=\s*([0-9]+)", line)
        if match:
            attrs[key] = match.group(1)
    return attrs


def lower_text(text: str) -> Module:
    name_match = re.search(r"tt\.func\s+public\s+@([\w_]+)", text)
    module = Module(name_match.group(1) if name_match else "unknown")

    for line in text.splitlines():
        res = result_name(line)
        typ = type_after_colon(line)
        if "tt.get_program_id" in line and res:
            module.ops.append(Op("program_id", results=[res], attrs={"axis": "0"}, typ=typ))
        elif "arith.constant" in line and res:
            value = re.search(r"arith\.constant\s+([^:]+)", line)
            module.ops.append(Op("const", results=[res], attrs={"value": (value.group(1).strip() if value else "?")}, typ=typ))
        elif "arith.muli" in line and res:
            module.ops.append(Op("mul", args=operands_after("arith.muli", line), results=[res], typ=typ))
        elif "tt.make_range" in line and res:
            module.ops.append(Op("arange", results=[res], attrs=parse_range_attrs(line), typ=typ))
        elif "arith.addi" in line and res:
            module.ops.append(Op("add", args=operands_after("arith.addi", line), results=[res], typ=typ))
        elif "arith.cmpi" in line and res:
            module.ops.append(Op("cmp_lt", args=operands_after("arith.cmpi", line), results=[res], typ=typ))
        elif "tt.addptr" in line and res:
            module.ops.append(Op("ptr_add", args=operands_after("tt.addptr", line), results=[res], typ=typ))
        elif "tt.load" in line and res:
            module.ops.append(Op("load", args=operands_after("tt.load", line), results=[res], typ=typ))
        elif "arith.addf" in line and res:
            module.ops.append(Op("add", args=operands_after("arith.addf", line), results=[res], typ=typ))
        elif "tt.store" in line:
            module.ops.append(Op("store", args=operands_after("tt.store", line), typ=typ))

    return module


def lower_file(path: Path) -> Module:
    return lower_text(path.read_text(encoding="utf-8"))
