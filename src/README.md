# src

自有代码目录。当前处于规划阶段，尚无实现。按 M0 的推进逐步加入，例如：

```text
src/
├── pose_convert/      # SLAM 位姿 → 3DGS 训练格式转换、坐标/尺度对齐
├── data/              # 自采数据整理、COLMAP/SLAM 结果解析
├── gs/                # 3DGS 训练/压缩/渲染相关自有改动
├── cuda/              # 自写/优化的 CUDA kernel
├── bench/             # 端到端与分阶段计时、指标采集
└── deploy/            # TensorRT/ONNX/端侧运行时
```

约定：

- 优先复用成熟上游（ORB-SLAM3、COLMAP、gsplat、nerfstudio），把上游放在 `third_party/` 之外或独立环境；
- 自有改动必须能通过 `git diff`/补丁与上游区分，并在实验记录中说明；
- 每个模块配最小可运行命令（M0 起逐步补充）；
- 不提交数据、权重、生成的大文件。
