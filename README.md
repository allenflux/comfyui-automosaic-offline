<h1 align="center"><img width="100%" src="docs-cn/art/header.svg" alt="AutoMosaic · 检测视频中的指定目标并添加马赛克"></h1>

<p align="center"><a href="#catalog"><img src="docs-cn/art/catalog.svg" alt="节点索引" width="144"></a>　<a href="#install"><img src="docs-cn/art/setup.svg" alt="安装指南" width="144"></a></p>

用 YOLO 检测目标，并在检测区域叠加马赛克。可先用单张图片检查覆盖范围，再选择图像序列或视频节点处理整段素材。

## 使用示例

![加载检测模型 → 选择目标类别 → 设置马赛克像素大小 → 检查画面遮挡范围](docs-cn/art/workflow.svg)

<a name="install"></a>

## 安装与定位

接口参考版本 **1.0.6**　·　**3** 个节点　·　部署基线 **Linux x86_64 / Python 3.12 / ComfyUI 0.48.1**

配置好对应的 Registry 后，执行以下命令。`--no-deps` 会跳过依赖安装，运行时使用镜像和包内提供的依赖。

```bash
comfy node install comfyui-automosaic-offline@1.0.6 --mode local --no-deps --exit-on-fail
```

重启 ComfyUI 后，在画布上双击并搜索 **Mosaic Image (YOLO + Supervision)**。导入 API 工作流时，用下表中的 `class_type` 核对节点标识。

<a name="catalog"></a>

## 节点索引

点击节点名查看接线图。实线表示必填输入或输出，虚线表示可选输入。`COMBO` 表示下拉选择。端口较多时，图中每组展示前四项，完整顺序见图下方的表格。

| 节点接线图 | 工作流 class_type | 必填 / 可选 | 输出类型 |
|:---|:---|---:|:---|
| [Mosaic Image (YOLO + Supervision)](#node-1) | `MosaicImageNode_YOLO_Supervision` | 7 / 2 | `IMAGE` |
| [Mosaic Image Sequence (YOLO + Supervision)](#node-2) | `MosaicImageSequenceNode_YOLO_Supervision` | 9 / 1 | 执行终点 |
| [Mosaic Video (YOLO + Supervision)](#node-3) | `MosaicVideoNode_YOLO_Supervision` | 8 / 0 | 执行终点 |

<a name="node-1"></a>

### Mosaic Image (YOLO + Supervision)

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

<a name="node-2"></a>

### Mosaic Image Sequence (YOLO + Supervision)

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

<a name="node-3"></a>

### Mosaic Video (YOLO + Supervision)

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

## 参考资料

[打包说明](PACKAGING.md)　 / 　[原版说明](#original)

<a name="original"></a>

## 原版说明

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
