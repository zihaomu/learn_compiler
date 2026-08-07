# 第 4 阶段：MLIR / Triton dialect / pass

本阶段目标：先用一个 toy pass 明白 MLIR pass 的工作模型，再迁移到真实 FlagTree pass。

真实 MLIR pass 的套路通常是：

```text
TableGen 定义 op/pass
  -> C++ pass 中 walk/match op
  -> rewrite 或改 attribute
  -> 注册到 pybind pass wrapper
  -> lit + FileCheck 测试
  -> backend compiler.py 加入 pass pipeline
```

## 离线实验：toy MLIR pass

```bash
cd /home/zihaomu/bigssd_workspace/flagos_workspace/learn_compiler
python3 04_mlir_dialect_pass/toy_mlir_pass.py
python3 04_mlir_dialect_pass/toy_mlir_pass.py --check
```

这个 toy pass 做两件事：

1. 找到 `tt.load`，加上 `{learn.annotated = true}`。
2. 找到 `tt.addf %x, %zero`，rewrite 成 `toy.alias %x`。

它对应真实 MLIR pass 中的两个基本动作：

- mutate attribute
- pattern rewrite

## 真实 FlagTree 文件地图

如果你要新增一个真正的 Triton pass，先看：

- `include/triton/Dialect/Triton/Transforms/Passes.td`
- `include/triton/Dialect/Triton/Transforms/Passes.h`
- `lib/Dialect/Triton/Transforms/*.cpp`
- `python/src/passes.cc`
- `third_party/*/backend/compiler.py`
- `test/Triton/*.mlir`

如果你要新增一个真正的 dialect/op，先看：

- `include/triton/Dialect/Triton/IR/TritonOps.td`
- `include/triton/Dialect/TritonGPU/IR/TritonGPUOps.td`
- `lib/Dialect/Triton/IR/Ops.cpp`
- `lib/Dialect/TritonGPU/IR/Ops.cpp`

## 验收问题

- pass 为什么要在某一层 IR 上跑，而不是所有层都能跑？
- attribute mutation 和 op rewrite 的区别是什么？
- FileCheck 测的是语义信号，还是逐字符输出？
