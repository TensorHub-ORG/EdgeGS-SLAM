# Nsight 调优指南：从会点到能定位瓶颈

> Nsight 不是一个软件，而是一组工具的集合。在这个项目里，**nsys 用来看全局，ncu 用来看单个 kernel，compute-sanitizer/cuda-gdb 用来保证正确性**。别把它们当按钮课，要和自己的 kernel、自己的时间线绑定。

## 1. 工具地图：先学哪些

| 工具 | 作用 | 什么时候用 | 优先级 |
|---|---|---|---|
| **Nsight Systems（nsys）** | 系统级时间线：CPU 线程、CUDA API、kernel 启动、内存拷贝、同步、NVTX、GPU 利用率 | 端到端“为什么慢/为什么 GPU 在等” | ★★★★★ 必学 |
| **Nsight Compute（ncu）** | 单 kernel 性能分析：SpeedOfLight、占用率、访存、warp stall、roofline 等 | 找到了热点 kernel，要判断瓶颈并优化 | ★★★★★ CUDA 深度优化必学 |
| **compute-sanitizer** | 内存越界、未初始化访问、竞争等正确性检查 | 写完/改完 CUDA kernel、定位间歇性错误 | ★★★★☆ 必会基础 |
| **cuda-gdb** | CUDA 设备端调试 | 定位难以复现的设备端 bug | ★★★☆☆ 需要时学 |
| **Nsight Graphics** | 图形 API（Vulkan/OpenGL/D3D）帧调试与 GPU trace | 只有自己写非 CUDA 查看器时才用 | ★★☆☆☆ 暂缓 |
| **torch.profiler / NVTX** | PyTorch 算子级时间线；给代码阶段打标记 | 任何 PyTorch 项目的第一步 | ★★★★★ 先会 |
| **trtexec / Polygraphy** | TensorRT 推理计时、层剖析、ONNX 解析 | 有 TensorRT 模型之后 | ★★★★☆ 阶段 4 再学 |
| **jtop / tegrastats** | Jetson 功耗、温度、频率、内存 | M1 上板后每轮实验都看 | ★★★★★ 上板必会 |

> 不要混淆：nsys/ncu 是 profiling/analysis 工具，不是传统意义 debugger；查内存错误用 compute-sanitizer，查设备端断点用 cuda-gdb。

## 2. 官方与实战资料

### 官方文档（第一入口）

- [Nsight Systems User Guide](https://docs.nvidia.com/nsight-systems/UserGuide/index.html)：`nsys profile`、NVTX、统计报告、时间线分析、远程/容器使用。
- [Nsight Compute 文档首页](https://docs.nvidia.com/nsight-compute/NsightCompute/index.html)
- [Nsight Compute Kernel Profiling Guide](https://docs.nvidia.com/nsight-compute/KernelProfilingGuide/index.html)：**最重要**，解释指标含义、采集模式、replay、roofline 分析。
- [Nsight Compute CLI 手册](https://docs.nvidia.com/nsight-compute/NsightComputeCli/index.html)：`--kernel-name`、`--launch-skip`、`--launch-count`、`--set`、导出报告。
- [compute-sanitizer 文档](https://docs.nvidia.com/compute-sanitizer/)
- [CUDA C++ Programming Guide](https://docs.nvidia.com/cuda/cuda-c-programming-guide/) 与 [CUDA C++ Best Practices Guide](https://docs.nvidia.com/cuda/cuda-c-best-practices-guide/)
- [NVIDIA Nsight 教程中心](https://developer.nvidia.cn/tools-tutorials) / [Nsight Compute Videos](https://developer.nvidia.com/nsight-compute-videos)

### 视频与课程（选看，别刷完）

- GTC 2026：[Find the Bottleneck: Optimize AI Pipelines With Nsight Systems](https://www.nvidia.com/en-us/on-demand/session/gtc26-dlit81641/)（系统级瓶颈定位）；
- GTC 2026：[Profiling Python and AI Workloads with Nsight Compute](https://www.nvidia.com/en-us/on-demand/session/gtc26-dlit81545/)（PyTorch/Triton/Numba kernel）；
- [GPU MODE lectures](https://github.com/gpu-mode/lectures)：Lecture 1「Profiling and Integrating CUDA kernels in PyTorch」、Lecture 8「CUDA Performance Checklist」优先；
- NVIDIA DLI 有付费短课「Optimizing CUDA Machine Learning Codes With Nsight Profiling Tools」等，官方文档和 GTC 录像够用之后再考虑。

### 社区实战

- [How to Optimize a CUDA Matmul Kernel for cuBLAS-like Performance: a Worklog](https://siboehm.com/articles/22/CUDA-MMM)：跟着看一个 GEMM 如何用 profiler 数据一步步优化；
- [Horace He, Making Deep Learning Go Brrrr From First Principles](https://horace.io/brrr_intro.html)：建立 compute-bound / memory-bound / overhead 的直觉；
- PMPP（*Programming Massively Parallel Processors*）：补 CUDA/内存层次体系。

## 3. 三周上手训练（边做边学）

### 第 1 周：nsys + NVTX，建立全局观

目标：回答“整个流程的时间花在哪，GPU 有多少时间在空等？”

练习：

1. 写一个含数据加载、H2D 拷贝、GPU 计算、D2H 拷贝的小 PyTorch 脚本；
2. 用 `torch.cuda.nvtx.range_push/pop` 或 `nvtx` 标注阶段；
3. 运行：

   ```bash
   nsys profile --trace=cuda,nvtx,osrt --stats=true -o warmup python your_script.py
   nsys stats warmup.nsys-rep
   ```

4. 在时间线里回答：kernel 启动间隔多大？有没有不必要的同步/拷贝？CPU 是否成为瓶颈？GPU 时间线里的空白是什么造成的？

**产出**：一张带标注的时间线截图 + 5 条观察。

### 第 2 周：ncu + 简单 kernel，学会看指标

目标：能对一个 kernel 说出“它是 memory-bound 还是 compute-bound，为什么，下一步怎么改”。

练习对象：vector add → reduction → transpose → GEMM（至少做两个）。

```bash
ncu --set full --kernel-name regex:.*reduce.* --launch-skip 2 --launch-count 1 python warmup.py
```

（`--set full` 会多次 replay，较慢；初学可用 `--set basic` 或按 section 选择 `SpeedOfLight`、`MemoryWorkloadAnalysis`、`Occupancy`、`SchedulerStats`、`WarpStateStats`。）

必须理解的指标/概念：

| 概念 | 要回答的问题 |
|---|---|
| SpeedOfLight（SM % / Memory %） | 当前更接近算力上限还是带宽上限？ |
| Achieved Occupancy / Theoretical Occupancy | 占用率够不够？为什么低（寄存器、共享内存、block 大小）？ |
| Registers per thread / Shared Memory | 是否限制了可同时驻留的 warp 数？ |
| Global Load/Store、Sectors per request | 访存是否合并？有没有多余的内存事务？ |
| L1/L2 hit rate、Memory throughput | 数据重用怎么样？瓶颈在 HBM/L2/L1 还是指令？ |
| Warp Stall（long scoreboard、barrier、wait 等） | warp 在等什么？ |
| Instruction mix / tensor pipe utilization | 计算管线是否用上？有没有低效指令？ |

**产出**：对一个 kernel 的优化前后对比（例如合并访存、tile、减少同步），写明改了什么、指标如何变化。

### 第 3 周：回到 gsplat，用真实 kernel 练习

1. 用 nsys 跑一段 3DGS 训练或渲染，列出 GPU kernel 时间 Top 10；
2. 关注投影（projection）、排序（sorting）、光栅化/alpha blending、SH 计算、密度控制相关 kernel；
3. 选一个耗时高且 Kernel Profiling Guide 能解释的 kernel，用 ncu 抓 1 次 launch；
4. 记录：grid/block、registers/thread、achieved occupancy、主要 stall、带宽/算力利用率、访存效率；
5. 提出一个可验证假设（例如 tile 过大导致 occupancy 低、非合并访问、共享内存 bank conflict、分支发散），做一次小改动并重新测量。

**产出**：`experiments/004-nsight-first-look` 的 profiling 报告。

## 4. 标准工作流

```text
① 明确问题：端到端慢？fps 低？内存大？某个阶段慢？
    │
② 建立可重复的最小测量：固定硬件、分辨率、输入、warmup、重复次数
    │
③ nsys：看端到端时间线 → 找最大空白/最长阶段/最热 kernel
    │
④ ncu：只 profile 关键 kernel（限制 --launch-count）→ 找瓶颈类型
    │
⑤ 提出假设 → 一次只改一个变量 → 正确性验证（compute-sanitizer/test）
    │
⑥ 重新测量：先看端到端收益，再看 kernel 指标是否如预期变化
    │
⑦ 记录：命令、版本、原始数据、结论、下一步
```

一个优秀结论的格式：

> 假设：rasterizer 的混合阶段受共享内存 bank conflict 限制。  
> 改动：将 XX 的访问步长从 A 改为 B。  
> 证据：ncu 显示 l1tex__data_bank_conflicts 从 X 降到 Y，warp stall 降低，achieved occupancy 从 P 到 Q；端到端渲染 FPS 从 U 到 V（同一质量、同一功耗模式）。

## 5. 命令速查

```bash
# nsys：端到端时间线 + 统计
nsys profile --trace=cuda,nvtx,osrt --stats=true -o run1 python app.py
nsys stats run1.nsys-rep

# nsys：列出可用 report 类型
nsys stats --help-reports

# ncu：按 kernel 名过滤，只抓一次
ncu --set full --kernel-name regex:.*raster.* --launch-skip 5 --launch-count 1 python app.py

# ncu：按 NVTX range 过滤（先给代码加标记）
ncu --nvtx --nvtx-include "render/" python app.py

# compute-sanitizer：越界/未初始化/竞争
compute-sanitizer --tool memcheck python app.py
compute-sanitizer --tool racecheck python app.py

# PyTorch 侧
torch.profiler.profile(activities=[ProfilerActivity.CPU, ProfilerActivity.CUDA])
```

> 命令选项随版本变化，用前先看 `nsys profile --help` / `ncu --help`。

## 6. 坑与注意事项

1. **ncu 不能用来测真实端到端延迟**：它会 replay kernel 多次，且可能锁频/改变缓存状态。真实延迟用 nsys 时间线、CUDA Event 或整机基准测。
2. **先保证有足够样本**：每个配置至少 warmup 5—10 次，正式测 20—50 帧或 3 次完整运行，报告中位数和 p95，而非单次最好值。
3. **权限问题**：云 GPU/容器/部分虚拟机可能没有 GPU 性能计数器权限（ncu 报错 `ERR_NVGPUCTRPERM` 之类）。认真学 profiling 优先本地 RTX 或允许计数器的裸机环境。
4. **Jetson 平台差异**：nsys 一般最稳；ncu 可用但部分能力（如 Orin 上锁频）受限；功耗、频率、温度用 `jtop`/`tegrastats` 同步记录，性能要在固定功耗模式下比较。
5. **固定变量**：同一个 GPU、驱动、功耗模式、输入大小、batch、预热、显示开关；否则前后数字没意义。
6. **一次改一个东西**：同时换 tile 大小和线程块配置，得到收益也无法归因。
7. **看端到端，不只看 kernel**：kernel 快 20% 但多了拷贝/同步，整体可能更慢。
8. **ncu 先抓小范围**：不要对几万个 launch 无脑 `--set full`；用 `--launch-skip`、`--launch-count`、kernel 名或 NVTX 过滤。
9. **记录版本**：nsys/ncu/driver/CUDA/PyTorch 版本会影响可用指标，实验记录中写清楚。

## 7. 环境准备与自检（不写死个人环境）

每个人的系统、驱动、CUDA 和安装位置都不同，仓库里不记录任何人的本机环境。入组后从仓库根目录运行：

```bash
python scripts/check_env.py --out env.local.md
```

脚本会检查 GPU/驱动、`nvcc`、PyTorch 的 CUDA/cuDNN、`ncu`/`nsys`/`compute-sanitizer` 等，并把报告写到本地（`env.local.md` 已被 `.gitignore` 忽略，**不要提交**）。

常见情况：

- **`nsys` 或 `ncu` 已安装但不在 PATH**：从自检报告里找到可执行文件所在目录，加入当前 shell 的 PATH 即可。Linux/macOS：`export PATH="<nsys_bin_dir>:$PATH"`；Windows PowerShell：`$env:Path += ';<nsys_bin_dir>'`。
- **`compute-sanitizer` 随 CUDA Toolkit 提供**；`cuda-gdb` 在不同平台/安装包里可能不存在（例如 Windows 通常没有），需要设备端调试时在 Linux 环境确认，不影响本指南的 nsys/ncu 主线。
- **PyTorch 可能自带 CUDA runtime 与 cuDNN**：以 `torch.version.cuda`、`torch.backends.cudnn.version()` 为准；系统另装的 Toolkit/cuDNN 是给 `nvcc` 和自定义 C++/CUDA 扩展用的。自己编译扩展时，CUDA Toolkit 与 PyTorch 的 CUDA 版本应兼容，否则容易出现 ABI/链接问题。
- **Jetson/JetPack 的 CUDA、cuDNN、TensorRT 版本是打包耦合的**：上板后重新运行一次环境检查，以板端实际输出为准，不要套用桌面机的版本组合。
- **显存/内存有限也能开始**：小 kernel、nsys 时间线和低分辨率小场景 3DGS 都不需要很大显存；大场景训练再考虑云 GPU 或更大显存设备。
- **GPU 性能计数器权限**：ncu 在云容器里可能因权限受限无法采集；自检只能确认工具存在，能否采集以实际运行 `ncu` 为准。

## 8. 自检：你真的学会了吗？

- 能用 nsys 时间线指出一个“GPU 空闲但 CPU 很忙”或“GPU 忙但吞吐低”的片段，并解释原因；
- 能用 ncu 判断某 kernel 是 occupancy 受限、访存受限、指令受限还是同步等待；
- 能解释为什么一个改动让 kernel 变快/变慢，而不是只报数字；
- 能在 30 分钟内把一个陌生 PyTorch/CUDA 脚本的 Top 5 热点和大致瓶颈列出来；
- 知道 ncu 测出的数字为什么不能直接当端到端延迟。
