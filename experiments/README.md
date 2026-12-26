# 实验记录

每次实验一个目录，命名 `NNN-short-slug`，编号三位递增、不复用。新实验从 `TEMPLATE.md` 复制一份 `README.md` 开始填写。

## 现有实验

| 编号 | 阶段 | 主题 | 状态 | 一句话结论 |
|---|---|---|---|---|
| — | — | （尚无公共实验，从 `001` 开始） | — | — |

> 每次有新实验，请在此表追加一行；实验完成后把“状态”改为“完成/中止”，并写一句结论（含关键数字或失败原因）。

> **环境自检不计入公共实验**：`python scripts/check_env.py --out env.local.md` 的结果只保存在本地并被 `.gitignore` 忽略，不提交、不占用实验编号。只有需要团队复现的公共实验才登记到上表。

## 约定

- **先写假设，再跑实验**：假设要可证伪，避免“跑完看看结果再说”。
- **一次只改一个变量**；对照实验使用同一份数据、分辨率、硬件和功耗模式。
- **大文件不入库**：数据集、权重、`.ply`、`.nsys-rep`、`.ncu-rep`、视频放到仓库外或由 `.gitignore` 排除，记录中写清路径与生成命令。
- **失败也要记**：失败原因和排查过程也要写进实验记录。
- **可复现**：精确命令、配置、代码版本，以及必要的硬件/版本元数据（GPU/Orin 型号、显存、功耗模式、驱动、CUDA、PyTorch、cuDNN、JetPack/CANN 等）必须齐全；不要写个人绝对路径、用户名或设备序列号。
- **汇总**：可跨实验比较的指标填到 [benchmarks/results.csv](../benchmarks/results.csv)。

## 建议的目录结构

```text
experiments/006-compression-quantization-smoke/
├── README.md          # 实验记录（由 TEMPLATE.md 填写）
├── configs/           # 本次实验的配置（如 yaml/args）
├── logs/              # 控制台输出摘要、命令历史
└── artifacts/         # 小体积结果：曲线、表格、截图（大文件放外部）
```

## 命名示例

- `001-orb-slam3-tum-fr1-xyz`
- `002-3dgs-selfcapture-desk`
- `003-pose-to-3dgs-conversion`
- `004-nsight-first-look`
- `005-cpp-threads`
- `006-compression-quantization-smoke`
- `007-tools-basics`
- `008-m0-report`

## 实验模板字段

见 [TEMPLATE.md](TEMPLATE.md)。
