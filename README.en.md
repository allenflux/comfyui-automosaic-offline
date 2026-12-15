# AutoMosaic

[简体中文](README.md) · English

## About

Apply a mosaic to selected object classes in images, frame sequences or videos using YOLO detection.

**Features**

- Process still images, frame sequences and video files
- Filter detections by class, confidence and IoU threshold
- Set mosaic block size and processing batch size independently

<a name="catalog"></a>

[Browse all 3 nodes and wiring diagrams](#ports)

## Examples

<details>
<summary>Pixelate selected objects in a video</summary>

Nodes · [Mosaic Video (YOLO + Supervision)](#node-3)

![Pixelate selected objects in a video (Chinese diagram)](docs-cn/art/workflow.svg)

![Mosaic Video (YOLO + Supervision) wiring diagram](docs-cn/art/node-003.svg)

</details>

## ComfyUI workflow

Start with [Mosaic Video (YOLO + Supervision)](#node-3).

1. Load the detection model.
2. Choose the target classes.
3. Set the mosaic block size.
4. Review the covered areas.

<a name="install"></a>

## Installation

Install [ComfyUI](https://github.com/Comfy-Org/ComfyUI) and `comfy-cli`, then configure the CLI to use the registry that hosts this version.

```bash
comfy node install comfyui-automosaic-offline@1.0.6 --mode local --no-deps --exit-on-fail
```

`--no-deps` skips dependency installation. The package uses the libraries in the image and the bundle. Restart ComfyUI, double-click the canvas and search for `Mosaic Video (YOLO + Supervision)`.

Reference environment · Linux x86_64 · Python 3.12 · ComfyUI 0.48.1

<a name="ports"></a>

## Parameters and wiring

<a name="node-1"></a>

<details>
<summary>Mosaic Image (YOLO + Supervision)</summary>

Workflow ID `MosaicImageNode_YOLO_Supervision` · Menu `Video Processing/Mosaic`

![Mosaic Image (YOLO + Supervision) · wiring diagram](docs-cn/art/node-001.svg)

| Direction | Port or parameter | Type | Values or description |
|:---|:---|:---|:---|
| Required | `model` | `COMBO` | Dropdown |
| Required | `classes_to_detect` | `STRING` | Text |
| Required | `confidence_threshold` | `FLOAT` | 0.0 to 1.0 |
| Required | `iou_threshold` | `FLOAT` | 0.0 to 1.0 |
| Required | `mosaic_pixel_size` | `INT` | 1 to 150 |
| Required | `filename_prefix` | `STRING` | Text |
| Required | `batch_size` | `INT` | 1 to 128 |
| Optional | `optional_images` | `IMAGE` | Image batch |
| Optional | `image_folder_path` | `STRING` | Text |
| Output 1 | `processed_images` | `IMAGE` | Image batch |

This node can serve as a workflow output.

</details>

<a name="node-2"></a>

<details>
<summary>Mosaic Image Sequence (YOLO + Supervision)</summary>

Workflow ID `MosaicImageSequenceNode_YOLO_Supervision` · Menu `Video Processing/Mosaic`

![Mosaic Image Sequence (YOLO + Supervision) · wiring diagram](docs-cn/art/node-002.svg)

| Direction | Port or parameter | Type | Values or description |
|:---|:---|:---|:---|
| Required | `images` | `IMAGE` | Image batch |
| Required | `model` | `COMBO` | Dropdown |
| Required | `classes_to_detect` | `STRING` | Text |
| Required | `confidence_threshold` | `FLOAT` | 0.0 to 1.0 |
| Required | `iou_threshold` | `FLOAT` | 0.0 to 1.0 |
| Required | `mosaic_pixel_size` | `INT` | 5 to 150 |
| Required | `filename_prefix` | `STRING` | Text |
| Required | `fps` | `INT` | 1 to 60 |
| Required | `batch_size` | `INT` | 1 to 128 |
| Optional | `audio` | `AUDIO` | Audio |

This node can serve as a workflow output.

</details>

<a name="node-3"></a>

<details>
<summary>Mosaic Video (YOLO + Supervision)</summary>

Workflow ID `MosaicVideoNode_YOLO_Supervision` · Menu `Video Processing/Mosaic`

![Mosaic Video (YOLO + Supervision) · wiring diagram](docs-cn/art/node-003.svg)

| Direction | Port or parameter | Type | Values or description |
|:---|:---|:---|:---|
| Required | `video_path` | `STRING` | Text |
| Required | `model` | `COMBO` | Dropdown |
| Required | `classes_to_detect` | `STRING` | Text |
| Required | `confidence_threshold` | `FLOAT` | 0.0 to 1.0 |
| Required | `iou_threshold` | `FLOAT` | 0.0 to 1.0 |
| Required | `mosaic_pixel_size` | `INT` | 5 to 150 |
| Required | `filename_prefix` | `STRING` | Text |
| Required | `batch_size` | `INT` | 1 to 128 |

This node can serve as a workflow output.

</details>

---

[Packaging](PACKAGING.md) · [Original documentation](README.md#original)
