
import cv2
import os

def create_mask_video(
    input_video,
    output_mask,
    x,
    y,
    width,
    height
):
    cap = cv2.VideoCapture(input_video)

    if not cap.isOpened():
        raise ValueError("Cannot open input video")

    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    if fps <= 0 or total_frames <= 0:
        cap.release()
        raise ValueError("Invalid video metadata")

    x1 = max(0, min(frame_width, int(x * frame_width)))
    y1 = max(0, min(frame_height, int(y * frame_height)))
    x2 = max(x1, min(frame_width, int((x + width) * frame_width)))
    y2 = max(y1, min(frame_height, int((y + height) * frame_height)))

    os.makedirs(os.path.dirname(output_mask) or ".", exist_ok=True)

    writer = cv2.VideoWriter(
        output_mask,
        cv2.VideoWriter_fourcc(*"mp4v"),
        fps,
        (frame_width, frame_height),
        True
    )

    if not writer.isOpened():
        cap.release()
        raise ValueError("Cannot create mask video")

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break

            mask = frame.copy()
            mask[:] = 0

            cv2.rectangle(
                mask,
                (x1, y1),
                (x2, y2),
                (255, 255, 255),
                -1
            )

            writer.write(mask)
    finally:
        cap.release()
        writer.release()

    return {
        "fps": fps,
        "frames": total_frames,
        "width": frame_width,
        "height": frame_height
    }
