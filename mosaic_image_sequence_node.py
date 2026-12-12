import os
import cv2
import torch
import numpy as np
import folder_paths
from ._runtime import detection_runtime, model_choices, model_path_for
import time
import shutil
import subprocess



class MosaicImageSequenceNode:
    def __init__(self):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"

    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "images": ("IMAGE",),
                "model": (model_choices(), ),
                "classes_to_detect": ("STRING", {"default": "0"}),
                "confidence_threshold": ("FLOAT", {"default": 0.2, "min": 0.0, "max": 1.0, "step": 0.05}),
                "iou_threshold": ("FLOAT", {"default": 0.3, "min": 0.0, "max": 1.0, "step": 0.05}),
                "mosaic_pixel_size": ("INT", {"default": 30, "min": 5, "max": 150, "step": 1}),
                "filename_prefix": ("STRING", {"default": "mosaiced_from_sequence"}),
                "fps": ("INT", {"default": 24, "min": 1, "max": 60}),
                "batch_size": ("INT", {"default": 16, "min": 1, "max": 128}),
            },
            "optional": {
                "audio": ("AUDIO",),
            }
        }

    RETURN_TYPES = ()
    RETURN_NAMES = ()
    FUNCTION = "process_images"
    CATEGORY = "Video Processing/Mosaic"
    OUTPUT_NODE = True

    def process_images(self, images, model, classes_to_detect, confidence_threshold, iou_threshold, mosaic_pixel_size, filename_prefix, fps, batch_size, audio=None, _num_workers=0):
        model_path = model_path_for(model)
        ffmpeg = None
        if isinstance(audio, dict) and audio.get("waveform") is not None:
            ffmpeg = shutil.which("ffmpeg")
            if not ffmpeg:
                raise FileNotFoundError(
                    "AutoMosaic 已连接 audio 输入，合并音轨需要 ffmpeg。请把 ffmpeg 所在目录加入 ComfyUI 进程的 PATH。"
                )

        output_directory = folder_paths.get_output_directory()
        os.makedirs(output_directory, exist_ok=True)
        
        timestamp = int(time.time())
        base_filename = f"{filename_prefix}_{timestamp}"
        temp_video_path = os.path.join(output_directory, f"temp_{base_filename}.mp4")
        final_output_path = os.path.join(output_directory, f"{base_filename}.mp4")

        try:
            target_classes = [int(x.strip()) for x in classes_to_detect.split(',') if x.strip()] if classes_to_detect else []
        except ValueError:
            raise ValueError("Classes must be a comma-separated list of integers.")

        YOLO, sv = detection_runtime()
        yolo_model = YOLO(model_path).to(self.device)
        pixelate_annotator = sv.PixelateAnnotator(pixel_size=mosaic_pixel_size)

        first_frame = images[0].cpu().numpy()
        height, width, _ = first_frame.shape
        
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(temp_video_path, fourcc, fps, (width, height))

        total_frames = len(images)
        print(f"Processing {total_frames} frames..._")
        
        frames_to_process_np = []
        for i, image_tensor in enumerate(images):
            frame_np = (image_tensor.cpu().numpy() * 255).astype(np.uint8)
            frames_to_process_np.append(frame_np)

            if len(frames_to_process_np) == batch_size or i == total_frames - 1:
                self.process_and_write_batch(frames_to_process_np, yolo_model, pixelate_annotator, target_classes, confidence_threshold, iou_threshold, out)
                frames_to_process_np = []

        out.release()

        # --- Audio Handling ---
        a_waveform = None
        if audio is not None:
            try:
                a_waveform = audio['waveform']
            except:
                pass
        
        if a_waveform is not None:
            print("INFO: Merging processed video with provided audio...")
            channels = audio['waveform'].size(1)
            mux_args = [ffmpeg, '-i', temp_video_path, '-ar', str(audio['sample_rate']), '-ac', str(channels), '-f', 'f32le', '-i', '-', '-c:v', 'copy', '-c:a', 'aac', '-strict', 'experimental', '-y', final_output_path]
            audio_data = audio['waveform'].squeeze(0).transpose(0,1).numpy().tobytes()
            subprocess.run(mux_args, input=audio_data, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        else:
            print("INFO: No audio stream provided. The output video will be silent.")
            os.rename(temp_video_path, final_output_path)

        # --- Cleanup ---
        if os.path.exists(temp_video_path): os.remove(temp_video_path)
        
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
