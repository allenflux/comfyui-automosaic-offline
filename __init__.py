# ComfyUI-AutoMosaic/__init__.py

from .mosaic_node import MosaicVideoNode
from .mosaic_image_sequence_node import MosaicImageSequenceNode
from .mosaic_image_node import MosaicImageNode  

# Mapping the node's internal class name to a unique ID for ComfyUI
NODE_CLASS_MAPPINGS = {
    "MosaicVideoNode_YOLO_Supervision": MosaicVideoNode,
    "MosaicImageSequenceNode_YOLO_Supervision": MosaicImageSequenceNode,
    "MosaicImageNode_YOLO_Supervision": MosaicImageNode
}

# Mapping the unique ID to a user-friendly display name in the UI
NODE_DISPLAY_NAME_MAPPINGS = {
    "MosaicVideoNode_YOLO_Supervision": "Mosaic Video (YOLO + Supervision)",
    "MosaicImageSequenceNode_YOLO_Supervision": "Mosaic Image Sequence (YOLO + Supervision)",
    "MosaicImageNode_YOLO_Supervision": "Mosaic Image (YOLO + Supervision)"
}

# This makes the mappings available to ComfyUI
__all__ = ['NODE_CLASS_MAPPINGS', 'NODE_DISPLAY_NAME_MAPPINGS']

print("### Loading: ComfyUIVideoMosaic ###")
