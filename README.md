<div align="center">
  <img src="assets/banner.svg" alt="EdgeGS-SLAM — TensorHub" width="100%" />
</div>

<p align="center">
  <img src="https://img.shields.io/badge/Team-TensorHub-0f172a?style=for-the-badge&amp;logo=github&amp;logoColor=white" alt="Team: TensorHub" />
  <img src="https://img.shields.io/badge/Status-Planning%20%26%20Onboarding-2563eb?style=for-the-badge" alt="Status: Planning and Onboarding" />
  <img src="https://img.shields.io/badge/Focus-Edge%20AI%20%C2%B7%203DGS%20%C2%B7%20SLAM-0d9488?style=for-the-badge" alt="Focus: Edge AI, 3DGS, SLAM" />
  <img src="https://img.shields.io/badge/Stack-CUDA%20%C2%B7%20TensorRT%20%C2%B7%20Jetson-7c3aed?style=for-the-badge" alt="Stack: CUDA, TensorRT, Jetson" />
</p>

<p align="center">
  <b>面向资源受限设备的实时 3DGS-SLAM</b><br />
  <sub>Learn · Reproduce · Measure · Optimize</sub>
</p>

---

**EdgeGS-SLAM** 是 [TensorHub](TEAM.md) 团队的开源学习与工程实践项目。我们不满足于“把开源仓库跑通”，而是从第一性原理出发，建立一条可测量、可复现、可优化的**端侧空间智能流水线**：贯通视觉 SLAM 的位姿、3D Gaussian Splatting 的重建与渲染，以及 CUDA/TensorRT 的推理优化，最终在 Jetson 级设备上回答三个问题——**跑得动吗？质量如何？代价是多少？**

> [!NOTE]
> **当前状态：`v0.1.0-planning` · 规划阶段**  
> 学习路线、12 周计划、评测规范与跨平台环境自检脚本已就绪；代码实现将从 **M0 · 桌面基线** 开始。TensorHub 成员请从 [TEAM.md](TEAM.md) 的新成员指南开始。

## 为什么是 EdgeGS-SLAM

| 维度 | 我们的做法 |
|---|---|
| **真实端侧约束** | 不只看桌面 GPU 的 FPS，而是在端侧设备上同时测量延迟、p95、内存、功耗与热降频 |
| **完整系统链路** | RGB-D/单目 + IMU → SLAM → 3DGS → 压缩/LOD → CUDA/TensorRT → Jetson/国产卡，每一层都能量化 |
| **工程与研究并重** | 复现强基线（Photo-SLAM、LightGaussian、Mobile-GS 等），再在真实瓶颈上做一个可归因的改进 |
| **可复现的团队学习** | 实验模板、基准表、论文笔记模板、环境自检；每个数字都带硬件、版本、配置与命令 |

## 系统架构

```mermaid
flowchart LR
    A["RGB-D / 单目 + IMU"] --> B["SLAM<br/>位姿 · 关键帧 · 回环"]
    B --> C["3DGS 建图<br/>gsplat · nerfstudio"]
    C --> D["地图压缩<br/>剪枝 · LOD · 量化"]
    D --> E["端侧推理与渲染<br/>CUDA · TensorRT · Jetson"]
    E --> F["可复现评测<br/>质量 · 延迟 · 内存 · 功耗"]
    E -.->|profiling 驱动优化| C
```

## 路线图

| 里程碑 | 目标 | 验收产出 | 状态 |
|---|---|---|---|
| **M0 · Desktop Baseline** | 桌面端跑通 SLAM 位姿 + 3DGS 训练/渲染，建立测量基线 | ATE 曲线、PSNR/SSIM、桌面 FPS、可复现脚本 | `Planned` |
| **M1 · On-Device Baseline** | 在 Jetson Orin 上跑通端到端 demo，记录第一版真机数据 | 真机演示、nsys 时间线、首版 benchmark 表 | `Planned` |
| **M2 · Deep Optimization** | 选一个方向做深：压缩/预算分配、功耗感知 LOD/CUDA、增量建图或异构卸载 | 同质量下的 FPS/内存/功耗提升、ncu 证据、消融实验 | `Planned` |
| **M3 · Extension & Release** | 可选国产卡卸载或小世界模型；整理开源与作品集 | 对比报告、技术博客、开源 release | `Planned` |

> 所有数字均待实测，由实验记录产生——这里没有“预计可达”的漂亮数字。详细周计划见 [里程碑与 12 周计划](docs/01-里程碑与12周计划.md)。

## 能力地图

| 层次 | 你会练到什么 | 最终落到哪里 |
|---|---|---|
| **视觉与几何** | 相机模型、多视图几何、SLAM、3DGS | 位姿跟踪、新视角渲染、ATE/PSNR 评测 |
| **端侧推理** | 量化、剪枝、蒸馏、TensorRT、ONNX | 轻量前端、压缩/LOD、端到端延迟与功耗 |
| **CUDA 与性能** | kernel、nsys、ncu、compute-sanitizer | rasterizer/排序/混合优化、可归因性能报告 |
| **硬件与系统** | GPU/NPU 架构、内存层次、功耗/热、异构流水线 | Jetson Orin、RKNN/Ascend/MUSA 对比 |

## 学习路径与文档

| 文档 | 内容 |
|---|---|
| [学习地图](docs/00-学习地图.md) | 端侧视觉的四层能力模型与分阶段学习路线 |
| [12 周计划](docs/01-里程碑与12周计划.md) | 逐周任务、M0—M3 验收标准与时间盒 |
| [资源清单](docs/02-资源清单.md) | 课程、开源项目、数据集、Nsight 与前沿论文 |
| [Nsight 调优指南](docs/03-Nsight调优指南.md) | nsys/ncu 的学习顺序、练习、指标与命令速查 |
| [论文阅读与端侧优化](docs/04-论文阅读与端侧优化.md) | 论文地图、阅读工作流、M2 候选贡献方向 |
| [硬件与实验环境](docs/05-硬件与实验环境.md) | 多机器环境约定、依赖版本坑、硬件采购顺序 |
| [实验评测与作品集](docs/06-实验评测与作品集.md) | 指标定义、公平对比、实验规范、面试表达 |
| [TEAM.md](TEAM.md) | TensorHub 团队定位、工作流与协作约定 |

## 快速开始

需要 Python 3.10+；环境自检仅依赖标准库，如已安装 PyTorch/CUDA 会一并检查。

```bash
git clone https://github.com/TensorHub-ORG/EdgeGS-SLAM.git
cd EdgeGS-SLAM

# 只读环境自检：报告写入本地 env.local.md（已被 .gitignore 忽略）
python scripts/check_env.py --out env.local.md
```

> [!IMPORTANT]
> **不要提交个人环境信息。** `env.local.md` 只留在本地；仓库中不写本机绝对路径、用户名、设备序列号或环境快照。实验记录只写复现所需的硬件/版本元数据。

然后从 [学习地图](docs/00-学习地图.md) 开始，按 [12 周计划](docs/01-里程碑与12周计划.md) 执行第一周任务。

## 仓库结构

```text
EdgeGS-SLAM/
├── README.md              # 项目主页
├── TEAM.md                # TensorHub 团队与协作约定
├── assets/                # README 视觉素材
├── docs/                  # 学习攻略、路线图、评测规范
├── experiments/           # 实验日志与模板（一人/一次实验一份）
├── benchmarks/            # 汇总结果表 results.csv
├── notes/                 # 论文与学习笔记（含模板）
├── scripts/               # check_env.py 等自动化脚本
├── src/                   # 自有代码（从 M0 开始逐步填充）
└── third_party/           # 上游仓库放置约定（源码不入库）
```

## 参与 TensorHub

1. 阅读 [TEAM.md](TEAM.md)，选择一个感兴趣的工作流：感知与 SLAM、3DGS 与渲染、端侧系统与 CUDA、评测与文档；
2. 完成新成员 onboarding，运行环境自检，在团队内认领你的第一个实验编号；
3. 用分支 + PR 提交实验记录、代码或文档；大文件不入库，结论以实测为准；
4. 每 1—2 周做一次短分享：做了什么、数字是什么、卡在哪里、下一步需要谁配合。

欢迎通过 Issue 提供建议或分享复现结果。让我们把**端侧推理、空间智能与软硬协同**做成真正可测量、可复现的工程能力。

---

<div align="center">
  <sub>Built with curiosity by <b>TensorHub</b> · License to be decided by the team · 2026</sub>
</div>
