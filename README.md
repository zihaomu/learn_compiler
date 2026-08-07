# FlagTree Compiler Learning Labs

这是一套面向“有 kernel/C++/Python 经验，但还不熟编译器”的 FlagTree 学习实验。

目标不是先读一堆抽象概念，而是用一组可运行的小实验，把下面这条线建立起来：

```text
Triton Python DSL
  -> AST / codegen
  -> TTIR
  -> TTGIR
  -> backend-specific IR / LLVM IR
  -> PTX / AMDGCN / vendor IR
  -> binary
  -> runtime launch
```

默认假设 FlagTree 在：

```text
/home/zihaomu/bigssd_workspace/flagos_workspace/FlagTree_workspace/FlagTree
```

如果你的 FlagTree 路径变了，可以设置：

```bash
export FLAGTREE_ROOT=/path/to/FlagTree
```

## 一键自检

这些实验大部分是纯 Python/文本分析，不依赖 GPU，也不会修改 FlagTree 源码。

```bash
cd /home/zihaomu/bigssd_workspace/flagos_workspace/learn_compiler
python3 run_all_checks.py
```

如果自检通过，说明这套 lab 的基础路径、样例 IR、pipeline probe、toy pass 和 MyIR 原型都能正常工作。

## 目录结构

```text
01_mental_model/
  用一个极小 toy compiler 建立 AST -> Typed IR -> rewrite pass -> pseudo assembly 的心智模型。

02_triton_ir_dump/
  学会观察 Triton/FlagTree 的真实 IR dump，并用样例 dump 先离线练习。

03_pipeline_reading/
  自动读取 FlagTree 源码，抽取 NVIDIA/AMD/TileIR 的 add_stages() pipeline。

04_mlir_dialect_pass/
  用一个 toy MLIR pass 练习 match、改 attribute、rewrite、golden check。

05_tle_tileir/
  研究 TLE 和 TileIR，尤其是 TileIR 如何作为新 IR stage 接入 FlagTree。

06_myir_integration/
  一个最小 MyIR 原型：TTIR-like text -> MyIR -> pseudo asm，模拟未来接入 FlagTree 的结构。
```

## 推荐节奏

第 1 周：做 `01_mental_model`，先把“编译器是一串有类型 IR rewrite”这件事跑通。

第 2 周：做 `02_triton_ir_dump`，开始看真实 Triton kernel 在每层 IR 的形状变化。

第 3-4 周：做 `03_pipeline_reading`，读懂 FlagTree 的 backend/stage 分工。

第 5-7 周：做 `04_mlir_dialect_pass`，把 MLIR dialect、TableGen、pass、FileCheck 的工作方式连起来。

第 8-9 周：做 `05_tle_tileir`，重点研究 TileIR 的接入方式。

之后：做 `06_myir_integration`，把自己的 IR 从 toy 版本逐渐换成真正 MLIR dialect。

## 每个实验的验收标准

每个阶段都要求你能回答三个问题：

1. 输入是什么？例如 Python AST、TTIR、TTGIR、MyIR。
2. 中间做了什么变换？例如 canonicalize、lowering、layout assignment、memory allocation。
3. 输出交给谁？例如下一个 IR stage、LLVM、assembler、runtime driver。
