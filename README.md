# AutoMosaic

简体中文 · [English](README.en.md)

## 简介

用 YOLO 检测目标，并在检测区域叠加马赛克。

**主要功能**

- 支持图片、帧序列和视频文件
- 按目标类别、置信度与 IoU 阈值筛选检测框
- 单独设置马赛克块大小和处理批量

<a name="catalog"></a>

[查看全部 3 个节点及接线图](#ports)

## 示例

<details>
<summary>给视频中的指定目标打码</summary>

相关节点　[Mosaic Video (YOLO + Supervision)](#node-3)

![给视频中的指定目标打码](docs-cn/art/workflow.svg)

![Mosaic Video (YOLO + Supervision) 接线图](docs-cn/art/node-003.svg)

</details>

## ComfyUI 工作流

在画布上添加 [Mosaic Video (YOLO + Supervision)](#node-3)。

用 YOLO 检测指定类别的目标，在检测区域叠加马赛克。先用单帧确认遮挡范围与像素块大小，再处理完整视频或图像序列。

<a name="install"></a>

## 安装

先安装 [ComfyUI](https://github.com/Comfy-Org/ComfyUI) 和 `comfy-cli`，将 CLI 指向提供此版本的 Registry。

```bash
comfy node install comfyui-automosaic-offline@1.0.6 --mode local --no-deps --exit-on-fail
```

`--no-deps` 会跳过依赖安装，运行时使用镜像和包中已有的依赖。重启 ComfyUI 后，双击画布搜索 `Mosaic Video (YOLO + Supervision)`。

参考环境为 Linux x86_64、Python 3.12 和 ComfyUI 0.48.1。

<a name="ports"></a>

## 参数与接线图

<a name="node-1"></a>

<details>
<summary>Mosaic Image (YOLO + Supervision)</summary>

工作流标识 `MosaicImageNode_YOLO_Supervision`　·　菜单 `Video Processing/Mosaic`

![Mosaic Image (YOLO + Supervision) · 接线图](docs-cn/art/node-001.svg)

| 方向 | 端口或参数 | 数据类型 | 说明或取值 |
|:---|:---|:---|:---|
| 必填 | `model` | `COMBO` | 下拉选项 |
| 必填 | `classes_to_detect` | `STRING` | 文本 |
| 必填 | `confidence_threshold` | `FLOAT` | 0.0 ～ 1.0 |
| 必填 | `iou_threshold` | `FLOAT` | 0.0 ～ 1.0 |
| 必填 | `mosaic_pixel_size` | `INT` | 1 ～ 150 |
| 必填 | `filename_prefix` | `STRING` | 文本 |
| 必填 | `batch_size` | `INT` | 1 ～ 128 |
| 可选 | `optional_images` | `IMAGE` | 图像批次 |
| 可选 | `image_folder_path` | `STRING` | 文本 |
| 输出 1 | `processed_images` | `IMAGE` | 图像批次 |

可作为工作流执行终点。

</details>

<a name="node-2"></a>

<details>
<summary>Mosaic Image Sequence (YOLO + Supervision)</summary>

工作流标识 `MosaicImageSequenceNode_YOLO_Supervision`　·　菜单 `Video Processing/Mosaic`

![Mosaic Image Sequence (YOLO + Supervision) · 接线图](docs-cn/art/node-002.svg)

| 方向 | 端口或参数 | 数据类型 | 说明或取值 |
|:---|:---|:---|:---|
| 必填 | `images` | `IMAGE` | 图像批次 |
| 必填 | `model` | `COMBO` | 下拉选项 |
| 必填 | `classes_to_detect` | `STRING` | 文本 |
| 必填 | `confidence_threshold` | `FLOAT` | 0.0 ～ 1.0 |
| 必填 | `iou_threshold` | `FLOAT` | 0.0 ～ 1.0 |
| 必填 | `mosaic_pixel_size` | `INT` | 5 ～ 150 |
| 必填 | `filename_prefix` | `STRING` | 文本 |
| 必填 | `fps` | `INT` | 1 ～ 60 |
| 必填 | `batch_size` | `INT` | 1 ～ 128 |
| 可选 | `audio` | `AUDIO` | 音频 |

可作为工作流执行终点。

</details>

<a name="node-3"></a>

<details>
<summary>Mosaic Video (YOLO + Supervision)</summary>

工作流标识 `MosaicVideoNode_YOLO_Supervision`　·　菜单 `Video Processing/Mosaic`

![Mosaic Video (YOLO + Supervision) · 接线图](docs-cn/art/node-003.svg)

| 方向 | 端口或参数 | 数据类型 | 说明或取值 |
|:---|:---|:---|:---|
| 必填 | `video_path` | `STRING` | 文本 |
| 必填 | `model` | `COMBO` | 下拉选项 |
| 必填 | `classes_to_detect` | `STRING` | 文本 |
| 必填 | `confidence_threshold` | `FLOAT` | 0.0 ～ 1.0 |
| 必填 | `iou_threshold` | `FLOAT` | 0.0 ～ 1.0 |
| 必填 | `mosaic_pixel_size` | `INT` | 5 ～ 150 |
| 必填 | `filename_prefix` | `STRING` | 文本 |
| 必填 | `batch_size` | `INT` | 1 ～ 128 |

可作为工作流执行终点。

</details>

---

[打包说明](PACKAGING.md)

<a name="original"></a>

<details>
<summary>展开查看原有文档、来源与版本说明</summary>

# comfyui-automosaic-offline

Offline-ready, memory-guarded ComfyUI custom node pack (`comfyui-automosaic`) prepared for air-gapped deployments and memory-bounded containers.

## Offline & Stability Hardening

- **Preflight RAM/VRAM OOM protection (`_offline_memory.py`)**: Guards large (`>= 64 MiB`) tensor allocations, concatenations, upscales, and batch repeats (`0` call sites) via ComfyUI `comfy.memory_management.check_cpu_allocation` (with cgroup v2/v1 fallback) and GPU free VRAM checks.
- **Zero startup/runtime pip installs**: Removed `install.py` / `requirements.txt` (`dependencies = []` in `pyproject.toml`) and neutralized `0` runtime pip call(s).
- **Offline-first model loading**: Enforced `local_files_only=True` on `0` HuggingFace loader/download call(s) (overridable via `COMFYUI_OFFLINE_ALLOW_DOWNLOAD=1`).
- **CPU-only & headless safety**: Guarded `0` `torch.cuda.empty_cache()` call(s) and `0` top-level `PromptServer.instance` reference(s).
- **Public sanitization**: 公开化元数据脱敏.
- **Built-in offline fallbacks**: none required.


</details>
