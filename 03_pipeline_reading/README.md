# 第 3 阶段：读 FlagTree pipeline

本阶段目标：读懂 FlagTree 如何选择 backend，如何拿到 stage 列表，如何逐 stage 编译。

核心文件：

- `python/triton/compiler/compiler.py`
- `python/triton/backends/compiler.py`
- `python/triton/backends/__init__.py`
- `third_party/nvidia/backend/compiler.py`
- `third_party/amd/backend/compiler.py`
- `third_party/tileir/backend/compiler.py`

## 实验：自动抽取 add_stages()

```bash
cd /home/zihaomu/bigssd_workspace/flagos_workspace/learn_compiler
python3 03_pipeline_reading/inspect_pipeline.py
python3 03_pipeline_reading/inspect_pipeline.py --check
```

你会看到类似：

```text
nvidia: ttir -> ttgir -> llir -> ptx -> cubin
amd:    ttir -> ttgir -> llir -> amdgcn -> hsaco
tileir: ttir -> tileir -> cubin
```

这正是多设备配合的核心：前端尽量统一，后端在合适层次分叉。

## 推荐阅读顺序

1. 先看 `BaseBackend.add_stages()` 的抽象接口。
2. 再看 `compile()` 如何调用 `backend.add_stages(stages, options, src.language)`。
3. 对比 NVIDIA 和 AMD：它们共享 `ttir/ttgir/llir` 大框架，但最终 assembler 和 binary 不同。
4. 最后看 TileIR：它示范了怎样把新 IR stage 插到 `ttir` 后面。

## 验收问题

- `compile()` 中哪个对象决定 stage 顺序？
- `IRSource` 为什么让你可以从 `.ttir` 或 `.ttgir` 文件中间开始编译？
- 新增一个 IR stage 时，至少要改哪些 backend glue？
