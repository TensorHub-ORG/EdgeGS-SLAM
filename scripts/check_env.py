#!/usr/bin/env python3
"""EdgeGS-SLAM 环境自检：只读，不安装/修改任何东西。

用法：
    python scripts/check_env.py
    python scripts/check_env.py --out experiments/000-env-baseline/results.md
"""

from __future__ import annotations

import argparse
import datetime as dt
import glob
import os
import platform
import re
import shutil
import subprocess
import sys
from pathlib import Path


def run(cmd: list[str], timeout: int = 15) -> str:
    """Run a command and return combined stdout (+ stderr on failure), stripped."""
    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
        )
    except FileNotFoundError:
        return "<not found>"
    except subprocess.TimeoutExpired:
        return "<timeout>"
    except OSError as exc:
        return f"<error: {exc}>"
    out = (proc.stdout or "").strip()
    err = (proc.stderr or "").strip()
    if proc.returncode != 0 and err:
        out = (out + "\n" + err).strip()
    return out or "<no output>"


def cell(value: object) -> str:
    """Escape a value for a Markdown table cell."""
    text = str(value).replace("\r", " ").replace("\n", "<br>").replace("|", "\\|")
    return text.strip() or "—"


def table(rows: list[tuple[str, object]]) -> list[str]:
    lines = ["| 项目 | 结果 |", "|---|---|"]
    lines += [f"| {cell(k)} | {cell(v)} |" for k, v in rows]
    return lines


def find_nvcc() -> tuple[str | None, str]:
    candidates: list[str | Path | None] = [shutil.which("nvcc")]
    for key, value in os.environ.items():
        if value and (key == "CUDA_HOME" or key.startswith("CUDA_PATH")):
            candidates.append(Path(value) / "bin" / ("nvcc.exe" if os.name == "nt" else "nvcc"))
    if os.name == "nt":
        candidates += sorted(glob.glob(r"C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\*\bin\nvcc.exe"), reverse=True)
    else:
        candidates += sorted(glob.glob("/usr/local/cuda*/bin/nvcc"), reverse=True)
    for c in candidates:
        if c and Path(c).is_file():
            return str(c), run([str(c), "--version"])
    return None, "<nvcc not found>"


def find_nsys() -> str | None:
    path = shutil.which("nsys")
    if path:
        return path
    if os.name == "nt":
        patterns = [
            r"C:\Program Files\NVIDIA Corporation\Nsight Systems*\target-windows-x64\nsys.exe",
            r"C:\Program Files\NVIDIA Corporation\Nsight Systems*\bin\nsys.exe",
        ]
        for pattern in patterns:
            hits = sorted(glob.glob(pattern), reverse=True)
            if hits:
                return hits[0]
    else:
        for candidate in sorted(glob.glob("/opt/nvidia/nsight-systems/*/bin/nsys"), reverse=True):
            if Path(candidate).is_file():
                return candidate
    return None


def find_tool(name: str) -> str | None:
    if name == "nsys":
        return find_nsys()
    path = shutil.which(name)
    if path:
        return path
    if name == "ncu" and os.name == "nt":
        hits = sorted(glob.glob(r"C:\Program Files\NVIDIA Corporation\Nsight Compute*\ncu.bat"), reverse=True)
        if hits:
            return hits[0]
    if os.name == "nt":
        for suffix in (".exe", ".bat"):
            hits = sorted(glob.glob(rf"C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\*\bin\{name}{suffix}"), reverse=True)
            if hits:
                return hits[0]
    return None


def parse_nvcc(text: str) -> str:
    m = re.search(r"release (\d+\.\d+),\s*V(\d+\.\d+\.\d+)", text)
    return f"{m.group(1)}（V{m.group(2)}）" if m else "未识别"


def find_system_cudnn() -> list[str]:
    """Return short descriptions of system cuDNN installations (not PyTorch's bundled copy)."""
    results: list[str] = []
    roots: list[Path] = []
    for key in ("CUDNN_PATH", "CUDNN_HOME"):
        if os.environ.get(key):
            roots.append(Path(os.environ[key]))
    if os.name == "nt":
        base = Path(r"C:\Program Files\NVIDIA\CUDNN")
        if base.is_dir():
            roots += sorted([p for p in base.iterdir() if p.is_dir()], reverse=True)
    else:
        for p in ("/usr/include", "/usr/local/cuda/include", "/usr/local/include"):
            roots.append(Path(p))
    seen: set[str] = set()
    for root in roots:
        if not root.exists():
            continue
        headers = list(root.glob("include/**/cudnn_version.h")) + [root / "include" / "cudnn_version.h"]
        for header in headers:
            if not header.is_file() or str(header) in seen:
                continue
            seen.add(str(header))
            text = header.read_text(encoding="utf-8", errors="ignore")
            major = re.search(r"#define\s+CUDNN_MAJOR\s+(\d+)", text)
            minor = re.search(r"#define\s+CUDNN_MINOR\s+(\d+)", text)
            patch = re.search(r"#define\s+CUDNN_PATCHLEVEL\s+(\d+)", text)
            if major and minor and patch:
                ver = f"{major.group(1)}.{minor.group(1)}.{patch.group(1)}"
                build = header.parent.name if header.parent.name not in ("include", "") else ""
                results.append(f"{ver} @ {header.parent}（构建标签: {build or '默认'}）")
    if not results:
        for key in ("CUDNN_PATH", "CUDNN_HOME"):
            if os.environ.get(key):
                results.append(f"环境变量 {key}={os.environ[key]}（未找到 cudnn_version.h）")
    return sorted(set(results))


def torch_rows() -> list[tuple[str, object]]:
    rows: list[tuple[str, object]] = []
    try:
        import torch  # type: ignore
    except Exception as exc:  # noqa: BLE001
        return [("PyTorch", f"未安装或导入失败：{exc!r}")]
    rows.append(("PyTorch", torch.__version__))
    rows.append(("torch.version.cuda", getattr(torch.version, "cuda", None) or "None"))
    rows.append(("torch.version.cudnn", getattr(torch.version, "cudnn", None) or "None"))
    try:
        available = torch.cuda.is_available()
    except Exception as exc:  # noqa: BLE001
        available = False
        rows.append(("torch.cuda.is_available()", f"检查失败：{exc!r}"))
    else:
        rows.append(("torch.cuda.is_available()", available))
    if available:
        try:
            count = torch.cuda.device_count()
            rows.append(("CUDA 设备数", count))
            for i in range(count):
                props = torch.cuda.get_device_properties(i)
                rows.append((f"GPU {i}", f"{props.name}; 显存 {props.total_memory / 1024**3:.2f} GiB; CC {props.major}.{props.minor}"))
            cudnn_v = torch.backends.cudnn.version()
            if cudnn_v:
                dotted = f"{cudnn_v // 10000}.{(cudnn_v % 10000) // 100}.{cudnn_v % 100}"
                rows.append(("PyTorch cudnn 版本", f"{dotted}（返回码 {cudnn_v}）"))
            rows.append(("torch.backends.cudnn.enabled", torch.backends.cudnn.enabled))
            try:
                torch.zeros(1, device="cuda")
                torch.cuda.synchronize()
                rows.append(("CUDA 分配冒烟测试", "通过"))
            except Exception as exc:  # noqa: BLE001
                rows.append(("CUDA 分配冒烟测试", f"失败：{exc!r}"))
            # On Windows, show where the loaded cudnn DLL actually comes from (best effort).
            if os.name == "nt":
                try:
                    import ctypes
                    k = ctypes.windll.kernel32
                    k.GetModuleHandleW.argtypes = [ctypes.c_wchar_p]
                    k.GetModuleHandleW.restype = ctypes.c_void_p
                    k.GetModuleFileNameW.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_uint]
                    h = k.GetModuleHandleW("cudnn64_9.dll")
                    if h:
                        buf = ctypes.create_unicode_buffer(1024)
                        k.GetModuleFileNameW(h, buf, 1024)
                        rows.append(("已加载的 cudnn64_9.dll", buf.value))
                except Exception:  # noqa: BLE001
                    pass
        except Exception as exc:  # noqa: BLE001
            rows.append(("CUDA 设备信息", f"读取失败：{exc!r}"))
    return rows


def build_report() -> str:
    now = dt.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %z")
    lines: list[str] = ["# EdgeGS-SLAM 环境自检", "", f"- 生成时间：{now}", f"- 主机平台：{platform.platform()}", f"- Python：{sys.version.split()[0]}（{sys.executable}）", ""]

    # GPU / driver
    smi_path = shutil.which("nvidia-smi")
    gpu_rows: list[tuple[str, object]] = []
    if smi_path:
        raw = run([smi_path, "--query-gpu=name,driver_version,memory.total", "--format=csv,noheader"])
        gpu_rows.append(("nvidia-smi 设备", raw))
        header = run([smi_path])
        m = re.search(r"CUDA (?:UMD )?Version:\s*([\d.]+)", header)
        if m:
            gpu_rows.append(("驱动报告的最高 CUDA 版本", m.group(1) + "（驱动支持上限，不等于已安装的 Toolkit）"))
    else:
        gpu_rows.append(("nvidia-smi", "未找到（可能没有 NVIDIA 驱动或不在 PATH）"))
    lines += ["## GPU 与驱动", ""] + table(gpu_rows) + [""]

    # CUDA Toolkit
    nvcc_path, nvcc_out = find_nvcc()
    cuda_rows: list[tuple[str, object]] = [
        ("nvcc 路径", nvcc_path or "未找到"),
        ("nvcc 版本", parse_nvcc(nvcc_out) if nvcc_path else "—"),
        ("CUDA_PATH", os.environ.get("CUDA_PATH", "未设置")),
        ("CUDA_HOME", os.environ.get("CUDA_HOME", "未设置")),
    ]
    for k in sorted(os.environ):
        if k.startswith("CUDA_PATH_V"):
            cuda_rows.append((k, os.environ[k]))
    if os.name == "nt":
        installs = sorted(glob.glob(r"C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v*"))
    else:
        installs = sorted(glob.glob("/usr/local/cuda*"))
    cuda_rows.append(("已发现的 Toolkit 目录", "<br>".join(installs) or "未发现"))
    lines += ["## CUDA Toolkit", ""] + table(cuda_rows) + [""]

    # cuDNN
    cudnn_system = find_system_cudnn()
    lines += ["## cuDNN", ""] + table([
        ("系统 cuDNN（独立安装）", "<br>".join(cudnn_system) or "未发现独立安装（可能仅存在于 PyTorch 等框架内置目录）"),
        ("CUDNN_PATH / CUDNN_HOME", f"{os.environ.get('CUDNN_PATH', '未设置')} / {os.environ.get('CUDNN_HOME', '未设置')}"),
        ("PATH 中含 CUDA/cuDNN 的条目", "<br>".join(p for p in os.environ.get("PATH", "").split(os.pathsep) if re.search(r"CUDA|CUDNN|NVIDIA", p, re.I)) or "—"),
    ]) + [""]

    # PyTorch
    lines += ["## PyTorch 与运行时", ""] + table(torch_rows()) + [""]

    # Nsight / CUDA tools
    tool_rows: list[tuple[str, object]] = []
    for name in ("ncu", "nsys", "compute-sanitizer", "cuda-gdb", "cuobjdump", "nvdisasm"):
        path = find_tool(name)
        if path:
            out = run([path, "--version"], timeout=10)
            first_lines = " / ".join(line.strip() for line in out.splitlines()[:3] if line.strip())
            tool_rows.append((name, f"{path} — {first_lines or '版本输出为空'}"))
        else:
            tool_rows.append((name, "未找到（不在 PATH，也未在常见安装目录发现）"))
    lines += ["## Nsight 与 CUDA 工具", ""] + table(tool_rows) + [""]

    lines += [
        "## 备注",
        "",
        "- 本脚本只读：不安装软件、不修改环境变量、不写入工作区（除非显式使用 `--out`）。",
        "- 驱动报告的 CUDA 版本是驱动支持上限；实际编译用 `nvcc` 的版本，实际训练/推理还取决于 PyTorch 等框架自带的运行时。",
        "- PyTorch 可能自带 cuDNN，其版本通过 `torch.backends.cudnn.version()` 查看；不要和系统 cuDNN 混为一谈。",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="EdgeGS-SLAM environment check (read-only)")
    parser.add_argument("--out", type=Path, help="optional path to save the Markdown report")
    args = parser.parse_args()

    text = build_report()
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except Exception:  # noqa: BLE001
            pass
    print(text)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text, encoding="utf-8")
        print(f"\n[saved] {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
