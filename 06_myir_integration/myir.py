from __future__ import annotations

import re
from dataclasses import dataclass, field


@dataclass
class Op:
    name: str
    args: list[str] = field(default_factory=list)
    results: list[str] = field(default_factory=list)
    attrs: dict[str, str] = field(default_factory=dict)
    typ: str = ""

    def to_text(self) -> str:
        result = ""
        if self.results:
            result = ", ".join(self.results) + " = "
        args = ", ".join(self.args)
        attrs = ""
        if self.attrs:
            body = ", ".join(f"{key}={value}" for key, value in sorted(self.attrs.items()))
            attrs = f" {{{body}}}"
        typ = f" : {self.typ}" if self.typ else ""
        return f"  {result}myir.{self.name}({args}){attrs}{typ}"


@dataclass
class Module:
    name: str
    ops: list[Op] = field(default_factory=list)

    def to_text(self) -> str:
        lines = [f"myir.module @{self.name} {{"]
        lines.extend(op.to_text() for op in self.ops)
        lines.append("}")
        return "\n".join(lines) + "\n"

    @staticmethod
    def from_text(text: str) -> "Module":
        header = re.search(r"myir\.module\s+@([\w_]+)", text)
        if not header:
            raise ValueError("Missing myir.module header")
        module = Module(header.group(1))
        for line in text.splitlines():
            line = line.strip()
            if not line or line.startswith("myir.module") or line == "}":
                continue
            match = re.match(
                r"(?:(%[\w_]+(?:,\s*%[\w_]+)*)\s*=\s*)?"
                r"myir\.([\w_]+)\(([^)]*)\)"
                r"(?:\s*\{([^}]*)\})?"
                r"(?:\s*:\s*(.*))?",
                line,
            )
            if not match:
                raise ValueError(f"Cannot parse MyIR line: {line}")
            result_text, name, arg_text, attr_text, typ = match.groups()
            results = [item.strip() for item in result_text.split(",")] if result_text else []
            args = [item.strip() for item in arg_text.split(",") if item.strip()]
            attrs: dict[str, str] = {}
            if attr_text:
                for item in attr_text.split(","):
                    key, value = item.split("=", 1)
                    attrs[key.strip()] = value.strip()
            module.ops.append(Op(name=name, args=args, results=results, attrs=attrs, typ=typ or ""))
        return module
