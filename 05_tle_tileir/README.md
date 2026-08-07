# 第 5 阶段：TLE 和 TileIR

本阶段目标：理解两条扩展路线。

TLE 更像“扩展 Triton 语言/语义”：

```text
Python API / tl.ext
  -> frontend semantic
  -> TLE dialect/op
  -> backend-specific lowering
```

TileIR 更像“新增中间/后端 IR stage”：

```text
TTIR
  -> TileIR
  -> tileiras
  -> cubin
```

你的目标是“做自己的 IR 并接入 FlagTree”，所以 TileIR 是最直接的参考。

## 实验：读取 TileIR 接入点

```bash
cd /home/zihaomu/bigssd_workspace/flagos_workspace/learn_compiler
python3 05_tle_tileir/tileir_pipeline_probe.py
python3 05_tle_tileir/tileir_pipeline_probe.py --check
```

这个脚本会读取本地 FlagTree 的：

- `third_party/tileir/backend/compiler.py`
- `third_party/tileir/backend/router.py`
- `third_party/tileir/backend/extend_core.py`
- `third_party/tileir/triton_tileir.cc`
- `third_party/tileir/lib/TritonToTileIR/TritonToTileIRPass.cpp`

重点观察：

- `add_stages()` 如何插入 `tileir` stage。
- `route_target()` 如何按 kernel 选择 TileIR 或原生 NVIDIA。
- `get_language_extension()` 如何把后端扩展暴露给 `tl.ext`。
- C++ pass 如何完成 `TritonToTileIR` lowering。

## 验收问题

- TileIR 是替换 TTIR，还是从 TTIR lowering 出来的下一层？
- 为什么 TileIR backend 仍然需要 driver？
- 如果你的 MyIR 只是中间 IR，是否一定要自己生成 binary？
