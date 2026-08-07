# 第 2 阶段：Triton 用户侧和 IR dump

本阶段目标：固定一个小 kernel，观察它在 `ttir`、`ttgir`、`llir`、`ptx/amdgcn` 中怎样变化。

## 离线实验：先看样例 dump

这个实验不需要 GPU。

```bash
cd /home/zihaomu/bigssd_workspace/flagos_workspace/learn_compiler
python3 02_triton_ir_dump/ir_lens.py --dump-dir 02_triton_ir_dump/sample_dumps
python3 02_triton_ir_dump/ir_lens.py --check
```

观察重点：

- `ttir` 里还比较接近 Triton 语义，例如 `tt.load`、`tt.store`。
- `ttgir` 里开始出现 layout/encoding，例如 `#blocked`、`ttg`。
- `llir` 进入 LLVM dialect 或 LLVM IR 风格，开始接近目标机器。
- `ptx/amdgcn` 已经是设备汇编文本。

## 真实 FlagTree dump 命令

先打印你应该执行的命令：

```bash
python3 02_triton_ir_dump/make_dump_command.py --kernel vector_add
python3 02_triton_ir_dump/make_dump_command.py --kernel matmul
```

如果环境里已经安装了本地 FlagTree，并且当前机器有可用 GPU，可以按脚本输出的命令跑。

典型形式是：

```bash
cd /home/zihaomu/bigssd_workspace/flagos_workspace/FlagTree_workspace/FlagTree
TRITON_ALWAYS_COMPILE=1 TRITON_KERNEL_DUMP=1 TRITON_DUMP_DIR=/tmp/flagtree-ir-dump python3 python/tutorials/01-vector-add.py --only_unit_test
```

跑完后用 `ir_lens.py` 总结：

```bash
python3 /home/zihaomu/bigssd_workspace/flagos_workspace/learn_compiler/02_triton_ir_dump/ir_lens.py --dump-dir /tmp/flagtree-ir-dump
```

## 验收问题

你要能回答：

- `tl.load` 在 `ttir`、`ttgir`、`llir`、设备汇编里分别长什么样？
- layout/encoding 是在哪一层开始出现的？
- shared memory 大小最终由哪类 pass 写入 metadata？
