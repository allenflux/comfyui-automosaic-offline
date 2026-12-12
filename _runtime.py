from pathlib import Path

import folder_paths


def _model_dir():
    return Path(folder_paths.models_dir) / "yolo"


def model_choices():
    directory = _model_dir()
    try:
        names = [p.name for p in directory.iterdir() if p.is_file() and p.suffix in {".pt", ".pth"}]
    except (FileNotFoundError, NotADirectoryError):
        names = []
    return names or [f"缺少 YOLO 权重，请放入 {directory}"]


def model_path_for(model):
    directory = _model_dir()
    path = directory / (model or "")
    if not path.is_file():
        raise FileNotFoundError(
            f"AutoMosaic 找不到节点参数 model 选择的 YOLO 权重 {model!r}。"
            f"请把 .pt 或 .pth 权重复制到 {directory} 并重新选择 model。"
        )
    return str(path)


def detection_runtime():
    try:
        from ultralytics import YOLO
        import supervision
    except ImportError as exc:
        raise RuntimeError(
            "AutoMosaic 需要 ultralytics 和 supervision。请在 ComfyUI 的 Python 环境中安装两者的离线 wheel。"
        ) from exc
    return YOLO, supervision
