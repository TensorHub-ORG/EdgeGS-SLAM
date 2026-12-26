# third_party

上游开源仓库不直接提交到本仓库（见 `.gitignore`）。建议在 `third_party/` 下单独克隆，固定 commit，并记录版本与许可证。

| 候选上游 | 用途 | 计划引入阶段 |
|---|---|---|
| [ORB-SLAM3](https://github.com/UZ-SLAMLab/ORB_SLAM3) | RGB-D/视觉 SLAM 位姿 | M0 |
| [COLMAP](https://colmap.github.io/) | SfM/位姿与 3DGS 数据准备 | M0 |
| [gsplat](https://github.com/nerfstudio-project/gsplat) | 3DGS 训练/渲染 CUDA 后端 | M0 |
| [nerfstudio](https://github.com/nerfstudio-project/nerfstudio) | 3DGS 训练/可视化 | M0（选一或与 gsplat 搭配） |
| [Photo-SLAM](https://github.com/HuajianUP/Photo-SLAM) | 实时 3DGS-SLAM 强基线 | M0—M1 |
| [MonoGS](https://github.com/muskie82/MonoGS) / [SplaTAM](https://github.com/cvg/SplaTAM) | 3DGS-SLAM 参考 | M1—M2 |
| [LightGaussian](https://lightgaussian.github.io/) / [Mini-Splatting](https://github.com/fangqihan/Mini-Splatting) | 压缩/预算基线 | M1—M2 |

## 约定

- 每个上游新建一个目录，记录来源 URL、commit/tag、许可证、本地补丁；
- 不把上游整个 `.git` 历史复制进本仓库；用脚本记录版本（后续可加 `scripts/setup_upstreams.ps1`）；
- 自己写的补丁/转换脚本放 `src/` 或 `experiments/`，不要直接改上游源码后不记录；
- 引入前确认许可证是否允许你的使用方式。
