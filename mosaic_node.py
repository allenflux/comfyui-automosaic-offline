import os
import cv2
import torch
import numpy as np
import folder_paths
from ._runtime import detection_runtime, model_choices, model_path_for
import shutil
import subprocess
import time



class MosaicVideoNode:
    def __init__(self):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"

    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "video_path": ("STRING", {"default": "X://path/to/your/video.mp4"}),
                "model": (model_choices(), ),
                "classes_to_detect": ("STRING", {"default": "0"}),
                "confidence_threshold": ("FLOAT", {"default": 0.2, "min": 0.0, "max": 1.0, "step": 0.05}),
                "iou_threshold": ("FLOAT", {"default": 0.3, "min": 0.0, "max": 1.0, "step": 0.05}),
                "mosaic_pixel_size": ("INT", {"default": 30, "min": 5, "max": 150, "step": 1}),
                "filename_prefix": ("STRING", {"default": "mosaiced"}),
                "batch_size": ("INT", {"default": 16, "min": 1, "max": 128}),
            }
        }

    RETURN_TYPES = ()
    RETURN_NAMES = ()
    FUNCTION = "process_video"
    CATEGORY = "Video Processing/Mosaic"
    OUTPUT_NODE = True

    def process_video(self, video_path, model, classes_to_detect, confidence_threshold, iou_threshold, mosaic_pixel_size, filename_prefix, batch_size, _num_workers=0):
        model_path = model_path_for(model)
        if not os.path.isfile(video_path):
            raise FileNotFoundError(f"节点参数 video_path 找不到视频文件 {video_path!r}。请填写已存在的本地视频绝对路径。")
        
        output_directory = folder_paths.get_output_directory()
        os.makedirs(output_directory, exist_ok=True)
        
        timestamp = int(time.time())
        base_filename = f"{filename_prefix}_{os.path.splitext(os.path.basename(video_path))[0]}_{timestamp}"
        
        temp_video_path = os.path.join(output_directory, f"temp_{base_filename}.mp4")
        temp_audio_path = os.path.join(output_directory, f"temp_{base_filename}.aac")
        final_output_path = os.path.join(output_directory, f"{base_filename}.mp4")

        try:
            target_classes = [int(x.strip()) for x in classes_to_detect.split(',') if x.strip()] if classes_to_detect else []
        except ValueError:
            raise ValueError("Classes must be a comma-separated list of integers.")

        YOLO, sv = detection_runtime()
        yolo_model = YOLO(model_path).to(self.device)
        pixelate_annotator = sv.PixelateAnnotator(pixel_size=mosaic_pixel_size)

        cap = cv2.VideoCapture(video_path)
        try:
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            fps = cap.get(cv2.CAP_PROP_FPS)
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(temp_video_path, fourcc, fps, (width, height))

            if total_frames > 0:
                print(f"Video loaded. Total frames: {total_frames}. Starting processing...")
                frames_batch = []
                frame_index = 0
                last_reported_progress = -1

                while True:
                    ret, frame = cap.read()
                    if not ret:
                        if frames_batch:
                            self.process_and_write_batch(frames_batch, yolo_model, pixelate_annotator, target_classes, confidence_threshold, iou_threshold, out)
                        break

                    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    frames_batch.append(frame_rgb)
                    frame_index += 1

                    if len(frames_batch) == batch_size:
                        self.process_and_write_batch(frames_batch, yolo_model, pixelate_annotator, target_classes, confidence_threshold, iou_threshold, out)
                        frames_batch = []

                    current_progress = int((frame_index / total_frames) * 100)
                    if current_progress > last_reported_progress:
                        print(f"  ... Progress: {current_progress}% ({frame_index}/{total_frames})")
                        last_reported_progress = current_progress
        finally:
            cap.release()
            if 'out' in locals() and out.isOpened():
                out.release()

        # --- Audio Handling --- 
        print("INFO: Extracting audio from source video...")
        ffmpeg = shutil.which("ffmpeg")
        extract_audio_command = [ffmpeg, '-i', video_path, '-vn', '-acodec', 'copy', '-y', temp_audio_path]
        
        try:
            if ffmpeg:
                subprocess.run(extract_audio_command, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            audio_extracted = bool(ffmpeg)
        except (subprocess.CalledProcessError, FileNotFoundError):
            audio_extracted = False

        if audio_extracted:
            print("INFO: Merging processed video with original audio...")
            merge_command = [ffmpeg, '-i', temp_video_path, '-i', temp_audio_path, '-c:v', 'copy', '-c:a', 'copy', '-y', final_output_path]
            subprocess.run(merge_command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        else:
            if not ffmpeg:
                print("AutoMosaic 未找到 ffmpeg，输出视频将没有音轨。保留音轨时请把 ffmpeg 所在目录加入 ComfyUI 进程的 PATH。")
            else:
                print("WARN: No audio stream found or failed to extract. The output video will be silent.")
            os.rename(temp_video_path, final_output_path)

        # --- Cleanup --- 
        if os.path.exists(temp_video_path): os.remove(temp_video_path)
        if os.path.exists(temp_audio_path): os.remove(temp_audio_path)

        print(f"Finished processing. Output saved to: {final_output_path}")
        
        return {
            "ui": {
                "videos": [{
                    "filename": os.path.basename(final_output_path),
                    "subfolder": "",
                    "type": "output",
                    "format": "video/mp4"
                }]
            }
        }

    def process_and_write_batch(self, frames_batch, yolo_model, pixelate_annotator, target_classes, confidence_threshold, iou_threshold, out_writer):
        _, sv = detection_runtime()
        results = yolo_model(frames_batch, conf=confidence_threshold, iou=iou_threshold, stream=False, verbose=False)
        
        for i, r in enumerate(results):
            original_frame = frames_batch[i]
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
            
            frame_bgr = cv2.cvtColor(processed_frame, cv2.COLOR_RGB2BGR)
            out_writer.write(frame_bgr)
