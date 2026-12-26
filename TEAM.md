# TensorHub

> **TensorHub** 是一个以端侧 AI 系统、推理优化与空间智能为主题的团队学习项目。我们用真实、可复现、可测量的工程项目来学习，而不是收集课程证书。

当前旗舰项目：[EdgeGS-SLAM](https://github.com/TensorHub-ORG/EdgeGS-SLAM) —— 面向资源受限设备的实时 3DGS-SLAM。

## 1. 我们希望一起练成的能力

| 能力 | 具体表现 |
|---|---|
| 端侧系统与性能工程 | 能定位瓶颈、用 nsys/ncu 证明问题、做 CUDA/内存/调度优化 |
| 模型与系统协同 | 量化、压缩、LOD、TensorRT、异构流水线 |
| 3D 视觉与几何 | SLAM、多视图几何、3DGS、空间重建 |
| 真实硬件与评测 | Jetson、国产 NPU/GPU、功耗/热/延迟测量 |
| 工程表达 | 可复现代码、实验记录、技术报告、清晰沟通 |

## 2. 学习方式

1. **先个人后协作**：每人先按 [学习地图](docs/00-学习地图.md) 打地基、跑通最小基线；有基础后再按模块认领任务，避免“一个人写、其他人看”。
2. **用项目反推学习**：每个阶段必须留下 artifact（代码、实验记录、笔记、博客）；不以“看完课程”为完成标准。
3. **公开可复现**：实验记录写清硬件/版本/命令/结果；大文件不入库；结论只基于实测。
4. **允许失败**：负结果、踩坑、复现失败都值得记录；但必须写清分析和下一步。
5. **定期分享**：建议每 1—2 周一次短分享：各自做了什么、数字是什么、卡在哪里、下一步需要谁配合。

## 3. 模块分工（按兴趣认领，可轮换）

| 工作流 | 范围 | 对应文档 |
|---|---|---|
| **感知与 SLAM** | ORB-SLAM3/VINS、位姿对齐、评测（ATE/RPE） | [学习地图](docs/00-学习地图.md)、[资源清单](docs/02-资源清单.md) |
| **3DGS 与渲染** | gsplat/nerfstudio、压缩、LOD、3DGS-SLAM | [论文阅读](docs/04-论文阅读与端侧优化.md) |
| **端侧系统与 CUDA** | Jetson、TensorRT、CUDA kernel、nsys/ncu、国产卡 | [Nsight 调优](docs/03-Nsight调优指南.md)、[硬件环境](docs/05-硬件与实验环境.md) |
| **评测与文档** | 基准协议、结果看板、复现脚本、报告/博客 | [实验评测与作品集](docs/06-实验评测与作品集.md) |

> 一个人可以跨多个工作流；目标是每个人都至少深入一个模块，同时理解上下游。

## 4. 新成员 Onboarding

```bash
# 1. 获取仓库
git clone https://github.com/TensorHub-ORG/EdgeGS-SLAM.git
cd EdgeGS-SLAM

# 2. 只读检查自己的环境，报告只留在本地、不入库
python scripts/check_env.py --out env.local.md
```

3. 读 [README.md](README.md) 与 [学习地图](docs/00-学习地图.md)；
4. 选一个工作流，从 [12 周计划](docs/01-里程碑与12周计划.md) 的第一项任务开始；
5. 在团队 issue/群聊里报备你要做的实验编号（`experiments/NNN-short-slug`），避免撞车；
6. 完成后提交 PR/分支：实验记录 + 可复现代码 + 必要文档更新。

## 5. 协作约定

- **分支**：`main` 保持可复现；个人开发用 `feat/<topic>`、`docs/<topic>`、`exp/<NNN>-<slug>` 等分支，通过 PR 合并（仓库建好后按团队实际流程调整）。
- **提交信息**：建议 Conventional Commits，例如 `feat(pose): add TUM pose conversion`、`docs(nsight): add profiling checklist`。
- **实验编号**：三位递增，在 [experiments/README.md](experiments/README.md) 登记；环境自检不占编号。
- **不提交**：个人绝对路径、用户名、主机名、设备序列号、密钥、Token、完整环境快照、数据集、模型权重、大型 profiling 报告。
- **上游代码**：放 `third_party/`（已忽略）并在 `third_party/README.md` 登记来源与 commit；自己改动要有记录、可区分。
- **引用与许可**：引用论文/代码/图片写清来源；引入第三方代码先看许可证；对外发布前由团队决定项目许可证。
- **硬件信息**：只在实验记录中写复现所需的型号/显存/版本/功耗模式，不写个人设备身份信息。
- **语言**：文档以中文为主，代码、变量、commit、issue 标题可用英文；同一文件保持风格一致。

## 6. 待团队一起决定的事项

- [ ] 默认分支保护规则与 PR 审核人
- [ ] 项目开源许可证
- [ ] 首次组会：确认各成员起点、每人认领的第一个工作流与实验
- [ ] 团队共享的云 GPU/Jetson/相机资源与预约方式
- [ ] 例会的固定时间与分享轮值
