# 第 1 阶段：编译器心智模型

本阶段目标：把编译器理解成“有类型的程序数据结构 + 一串 rewrite pass”。

你要先习惯三件事：

1. 源程序不是直接变成机器码，而是先变成 AST/IR。
2. 每一层 IR 都有类型、约束和合法性。
3. pass 本质上是在 IR 上做 pattern match 和 rewrite。

## 实验 1：toy compiler

```bash
cd /home/zihaomu/bigssd_workspace/flagos_workspace/learn_compiler
python3 01_mental_model/tiny_compiler.py
python3 01_mental_model/tiny_compiler.py --check
```

你会看到：

```text
AST
Typed IR
Optimized IR
Pseudo Assembly
```

重点观察：

- `program_id` 如何对应 kernel instance。
- `arange` 如何对应 vector lane。
- `mask` 如何保护越界 load/store。
- `x + 0` 这样的无效计算如何被 rewrite pass 删除。

## 实验 2：kernel 概念映射表

```bash
python3 01_mental_model/kernel_mapping.py
python3 01_mental_model/kernel_mapping.py --check
```

这个脚本把你熟悉的 kernel 概念映射到编译器概念：

- thread/block -> program id / launch grid
- vector lane -> tensor/vector value
- global memory -> pointer + load/store op
- shared memory -> memory space + allocation/lowering
- barrier -> synchronization op + backend lowering

## 验收问题

完成后你应该能解释：

- AST 和 IR 的区别是什么？
- type checking 和 lowering 分别保证什么？
- rewrite pass 为什么通常比“字符串替换代码”可靠？
