import sys
import os
import cv2
import numpy as np

# --- Conversion functions ---
def rgb888_to_rgb565(img):
    r = (img[...,0] >> 3).astype(np.uint16)
    g = (img[...,1] >> 2).astype(np.uint16)
    b = (img[...,2] >> 3).astype(np.uint16)
    return ((r << 11) | (g << 5) | b).astype(np.uint16)

def rgb565_to_rgb888(rgb565_frame):
    r = ((rgb565_frame >> 11) & 0x1F) << 3
    g = ((rgb565_frame >> 5) & 0x3F) << 2
    b = (rgb565_frame & 0x1F) << 3
    return np.stack([r, g, b], axis=-1).astype(np.uint8)

# --- Video to RGB565 ---
def video_to_rgb565(video_path, output_rgb565_path, width=128, height=64):
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise RuntimeError(f"Cannot open video {video_path}")

    with open(output_rgb565_path, "wb") as out_file:
        frame_count = 0
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            frame_resized = cv2.resize(frame, (width, height), interpolation=cv2.INTER_LANCZOS4)
            frame_rgb = cv2.cvtColor(frame_resized, cv2.COLOR_BGR2RGB)
            frame_565 = rgb888_to_rgb565(frame_rgb)
            out_file.write(frame_565.astype('<u2').tobytes())
            frame_count += 1
    cap.release()
    print(f"Saved {frame_count} frames to {output_rgb565_path}")
    return frame_count

# --- RGB565 to MP4 ---
def rgb565_to_mp4(rgb565_file, output_mp4, width=128, height=64, fps=30):
    frame_size_bytes = width * height * 2
    with open(rgb565_file, "rb") as f:
        raw_data = f.read()

    num_frames = len(raw_data) // frame_size_bytes
    print(f"Total frames: {num_frames}")

    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_mp4, fourcc, fps, (width, height))

    for i in range(num_frames):
        start = i * frame_size_bytes
        end = start + frame_size_bytes
        frame_bytes = raw_data[start:end]
        frame_565 = np.frombuffer(frame_bytes, dtype=np.uint16).reshape((height, width))
        frame_rgb = rgb565_to_rgb888(frame_565)  # still RGB
        frame_bgr = cv2.cvtColor(frame_rgb, cv2.COLOR_RGB2BGR)  # convert to BGR for VideoWriter
        out.write(frame_bgr)

    out.release()
    print(f"Reconstructed video saved to {output_mp4}")

# --- Main ---
if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: drag an MP4 file onto this script")
        sys.exit(1)

    input_video = sys.argv[1]
    folder, filename = os.path.split(input_video)
    name, _ = os.path.splitext(filename)

    rgb565_path = os.path.join(folder, f"{name}.rgb565")
    reconstructed_path = os.path.join(folder, f"{name}_reconstructed.mp4")

    video_to_rgb565(input_video, rgb565_path)
    rgb565_to_mp4(rgb565_path, reconstructed_path)
