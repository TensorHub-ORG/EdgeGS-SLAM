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
  <sub>TensorHub · 端侧 AI 系统学习项目</sub>
</p>

---

**EdgeGS-SLAM** 是 [TensorHub](TEAM.md) 团队的开源学习项目。目标是在 Jetson 级设备上跑通从相机输入到 3DGS 建图、渲染的流程，并基于真实硬件数据做推理与渲染优化。项目从复现公开基线开始，再选择具体问题做分析和改进，实验过程与结果都记录在仓库中。

> [!NOTE]
> **当前状态：`v0.1.0-planning` · 规划阶段**  
> 学习路线、12 周计划、评测规范与跨平台环境自检脚本已就绪；代码实现将从 **M0 · 桌面基线** 开始。TensorHub 成员请从 [TEAM.md](TEAM.md) 的新成员指南开始。

## 项目范围

| 方面 | 具体内容 |
|---|---|
| **运行条件** | 以 Jetson 级设备为最终目标，同时记录开发机或云 GPU 上的结果；关注延迟、p95、内存、功耗和热降频 |
| **处理流程** | RGB-D 或单目 + IMU 输入 → SLAM 位姿 → 3DGS 训练与渲染 → 压缩/LOD → CUDA/TensorRT 部署 |
| **优化问题** | 复现 Photo-SLAM、LightGaussian、Mobile-GS 等工作，在具体瓶颈上选一个改进点，做消融和对比 |
| **实验记录** | 每次实验保留硬件、版本、配置、命令和结果，方便复核和他人复用 |

## 系统架构

```mermaid
flowchart LR
    A["RGB-D / 单目 + IMU"] --> B["SLAM<br/>位姿 · 关键帧 · 回环"]
    B --> C["3DGS 建图<br/>gsplat · nerfstudio"]
    C --> D["地图压缩<br/>剪枝 · LOD · 量化"]
    D --> E["端侧推理与渲染<br/>CUDA · TensorRT · Jetson"]
    E --> F["评测<br/>质量 · 延迟 · 内存 · 功耗"]
    E -.->|profiling 结果| C
```

## 路线图

| 里程碑 | 目标 | 验收产出 | 状态 |
|---|---|---|---|
| **M0 · Desktop Baseline** | 桌面端跑通 SLAM 位姿 + 3DGS 训练/渲染，建立测量基线 | ATE 曲线、PSNR/SSIM、桌面 FPS、可复现脚本 | `Planned` |
| **M1 · On-Device Baseline** | 在 Jetson Orin 上跑通端到端 demo，记录第一版真机数据 | 真机演示、nsys 时间线、首版 benchmark 表 | `Planned` |
| **M2 · Deep Optimization** | 选一个方向做深：压缩/预算分配、功耗感知 LOD/CUDA、增量建图或异构卸载 | 同质量下的 FPS/内存/功耗提升、ncu 证据、消融实验 | `Planned` |
| **M3 · Extension & Release** | 可选国产卡卸载或小世界模型；整理开源与作品集 | 对比报告、技术博客、开源 release | `Planned` |

> 目前尚无实测结果。所有数字以实验记录和结果表为准；引用论文中的报告值时会单独注明来源。详细周计划见 [里程碑与 12 周计划](docs/01-里程碑与12周计划.md)。

## 涉及的知识与技能

| 层次 | 学习内容 | 在项目中的用途 |
|---|---|---|
| **视觉与几何** | 相机模型、多视图几何、SLAM、3DGS | 位姿跟踪、新视角渲染、ATE 与 PSNR 评测 |
| **端侧推理** | 量化、剪枝、蒸馏、TensorRT、ONNX | 轻量前端、压缩/LOD、延迟与功耗测量 |
| **CUDA 与性能** | kernel、nsys、ncu、compute-sanitizer | rasterizer、排序、混合阶段优化与性能分析 |
| **硬件与系统** | GPU/NPU 架构、内存层次、功耗与散热、异构流水线 | Jetson Orin、RKNN/Ascend/MUSA 对比实验 |

## 学习路径与文档

| 文档 | 内容 |
|---|---|
| [学习地图](docs/00-学习地图.md) | 端侧视觉涉及的四类能力与分阶段学习路线 |
| [12 周计划](docs/01-里程碑与12周计划.md) | 逐周任务、M0—M3 验收标准与时间盒 |
| [资源清单](docs/02-资源清单.md) | 课程、开源项目、数据集、Nsight 与前沿论文 |
| [Nsight 调优指南](docs/03-Nsight调优指南.md) | nsys/ncu 的学习顺序、练习、指标与命令速查 |
| [论文阅读与端侧优化](docs/04-论文阅读与端侧优化.md) | 论文地图、阅读工作流、M2 候选贡献方向 |
| [硬件与实验环境](docs/05-硬件与实验环境.md) | 多机器环境约定、常见版本问题、硬件采购顺序 |
| [实验评测与作品集](docs/06-实验评测与作品集.md) | 指标定义、公平对比、实验规范、面试表达 |
| [岗位 JD 与培养方案更新](docs/07-岗位JD与培养方案更新.md) | 2026-Q4 岗位样本、技能要求、对培养方案的调整建议与季度更新流程 |
| [TEAM.md](TEAM.md) | TensorHub 团队学习目标、工作流与协作约定 |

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

欢迎通过 Issue 提建议或分享复现结果。

---

<div align="center">
  <sub>© 2026 TensorHub · License to be decided by the team</sub>
</div>
