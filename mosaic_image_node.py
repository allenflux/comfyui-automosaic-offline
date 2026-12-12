import os
import cv2
import torch
import numpy as np
import folder_paths
from ._runtime import detection_runtime, model_choices, model_path_for
import time



class MosaicImageNode:
    def __init__(self):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"

    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "model": (model_choices(), ),
                "classes_to_detect": ("STRING", {"default": "0"}),
                "confidence_threshold": ("FLOAT", {"default": 0.2, "min": 0.0, "max": 1.0, "step": 0.05}),
                "iou_threshold": ("FLOAT", {"default": 0.3, "min": 0.0, "max": 1.0, "step": 0.05}),
                "mosaic_pixel_size": ("INT", {"default": 30, "min": 1, "max": 150, "step": 1}),
                "filename_prefix": ("STRING", {"default": "mosaiced_image"}),
                "batch_size": ("INT", {"default": 8, "min": 1, "max": 128}),
            },
            "optional": {
                "optional_images": ("IMAGE",),
                "image_folder_path": ("STRING", {"default": ""}),
            }
        }

    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("processed_images",)
    FUNCTION = "process_images"
    CATEGORY = "Video Processing/Mosaic" # 保持分类一致
    OUTPUT_NODE = True

    def process_images(self, model, classes_to_detect, confidence_threshold, iou_threshold, mosaic_pixel_size, filename_prefix, batch_size, optional_images=None, image_folder_path=None):
        
        # --- 输入验证和图像加载 ---
        frames_to_process_np = []
        
        # 优先使用来自节点的IMAGE输入
        if optional_images is not None:
            print("INFO: Processing images from IMAGE input node.")
            for image_tensor in optional_images:
                frame_np = (image_tensor.cpu().numpy() * 255).astype(np.uint8)
                frames_to_process_np.append(frame_np)
        
        # 如果没有IMAGE输入，则尝试从文件夹路径加载
        elif image_folder_path and os.path.isdir(image_folder_path):
            print(f"INFO: Loading images from folder: {image_folder_path}")
            valid_extensions = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
            try:
                for f in sorted(os.listdir(image_folder_path)):
                    ext = os.path.splitext(f)[1].lower()
                    if ext in valid_extensions:
                        image_path = os.path.join(image_folder_path, f)
                        img = cv2.imread(image_path)
                        if img is not None:
                            img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
                            frames_to_process_np.append(img_rgb)
            except Exception as e:
                raise IOError(f"Error reading images from folder: {e}")
        else:
            print("WARN: No valid image input provided. Returning empty output.")
            return (torch.tensor([]),)

        if not frames_to_process_np:
            print("WARN: No images found to process.")
            return (torch.tensor([]),)

        # --- 模型和处理器初始化 ---
        model_path = model_path_for(model)
        
        try:
            target_classes = [int(x.strip()) for x in classes_to_detect.split(',') if x.strip()] if classes_to_detect else []
        except ValueError:
            raise ValueError("Classes must be a comma-separated list of integers.")

        YOLO, sv = detection_runtime()
        yolo_model = YOLO(model_path).to(self.device)
        pixelate_annotator = sv.PixelateAnnotator(pixel_size=mosaic_pixel_size)
        
        output_directory = folder_paths.get_output_directory()
        os.makedirs(output_directory, exist_ok=True)

        # --- 批量处理图像 ---
        total_frames = len(frames_to_process_np)
        print(f"Processing {total_frames} images in batches of {batch_size}...")
        
        processed_frames_np = []
        for i in range(0, total_frames, batch_size):
            batch = frames_to_process_np[i:i+batch_size]
            results = yolo_model(batch, conf=confidence_threshold, iou=iou_threshold, stream=False, verbose=False)
            
            for j, r in enumerate(results):
                original_frame = batch[j]
                detections = sv.Detections.from_ultralytics(r)
                
                if target_classes:
                    mask = np.isin(detections.class_id, target_classes)
                    filtered_detections = detections[mask]
                else:
                    filtered_detections = detections

                if len(filtered_detections) > 0:
                    processed_frame = pixelate_annotator.annotate(
                        scene=original_frame.copy(),
                        detections=filtered_detections
                    )
                else:
                    processed_frame = original_frame
                
                processed_frames_np.append(processed_frame)

        # --- 输出准备 ---
        # 1. 保存处理后的图片到output文件夹
        saved_files_info = []
        timestamp = int(time.time())
        for idx, frame in enumerate(processed_frames_np):
            filename = f"{filename_prefix}_{timestamp}_{idx+1:04d}.png"
            output_path = os.path.join(output_directory, filename)
            
            # 将RGB格式的numpy数组转为BGR以供cv2保存
            frame_bgr = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
            cv2.imwrite(output_path, frame_bgr)
            
            saved_files_info.append({
                "filename": filename,
                "subfolder": "",
                "type": "output"
            })
            
        print(f"Finished processing. Saved {len(processed_frames_np)} images to output folder.")
        
        # 2. 将处理后的图片转为Tensor以供其他节点使用
        output_tensor = torch.from_numpy(np.array(processed_frames_np).astype(np.float32) / 255.0)
        
        return {
            "ui": {"images": saved_files_info},
            "result": (output_tensor,)
        }