# 第 6 阶段：MyIR 接入原型

这是为了你的最终目标准备的过渡实验：先不碰 FlagTree 源码，做一个最小 MyIR pipeline。

```text
TTIR-like text
  -> MyIR
  -> pseudo asm
```

运行：

```bash
cd /home/zihaomu/bigssd_workspace/flagos_workspace/learn_compiler
python3 06_myir_integration/run_demo.py
python3 06_myir_integration/run_demo.py --check
```

运行后会生成：

```text
06_myir_integration/out/vector_add.myir
06_myir_integration/out/vector_add.pseudoasm
06_myir_integration/out/manifest.json
```

## 这个 toy pipeline 和真实 FlagTree 的对应关系

| Toy prototype | Real FlagTree direction |
| --- | --- |
| `lower_ttir_to_myir.py` | `TritonToMyIRPass.cpp` |
| `myir.py` | MyIR dialect ops/types/attrs |
| `lower_myir_to_pseudo_asm.py` | MyIRToLLVM, MyIRToVendorIR, or external assembler |
| `run_demo.py` | backend `add_stages()` 中的 `make_myir()` / `make_binary()` |
| `examples/vector_add.ttir.mlir` | lit tests and dumped real TTIR |

## 迁移到 FlagTree 的最短路线

1. 先仿 TileIR 建 `third_party/myir/backend/compiler.py`。
2. 在 `add_stages()` 里插入 `stages["myir"] = ...`。
3. 先让 `myir` stage 只 round-trip，不做复杂优化。
4. 再把 `myir` 从文本格式换成 MLIR dialect。
5. 最后决定：MyIR 是回落到 TTGIR/LLVM，还是直接走自己的 assembler/runtime。

## 验收问题

- MyIR 的输入边界在哪里？TTIR、TTGIR，还是 Python AST？
- MyIR 的输出边界在哪里？TTGIR、LLVM IR，还是 vendor binary？
- 你的 IR 是为了表达硬件，还是为了表达优化机会？
