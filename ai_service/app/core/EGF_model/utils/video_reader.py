"""面部视频帧读取与预处理。"""

import logging

import numpy as np
from .facecrop import extract_face_tensors

logger = logging.getLogger(__name__)


def read_video(video_path, frames=75, size=224):
    """
    提取人脸并输出 ``(frames, 3, 224, 224)`` 格式数组。
    """
    # 按帧数估算时长（30fps）
    total_seconds = frames / 30
    start_time = 0.0
    end_time = total_seconds

    # 调用 facecrop 提取人脸张量
    face_tensor = extract_face_tensors(
        video_path=video_path,
        target_size=(size, size),
        start_time=start_time,
        end_time=end_time
    )

    if face_tensor is not None:

        # 转回模型需要的 [0,1] 格式
        mean = np.array([0.485, 0.456, 0.406]).reshape(1, 3, 1, 1)
        std = np.array([0.229, 0.224, 0.225]).reshape(1, 3, 1, 1)

        face_np = face_tensor.cpu().numpy()
        if len(face_np) == 0:
            logger.warning("视频未提取到有效人脸帧: %s", video_path)
            return np.array([], dtype="float32")

        face_np = face_np * std + mean
        face_np = np.clip(face_np, 0, 1)

        # 固定帧数
        if len(face_np) < frames:
            pad = np.repeat(face_np[-1:], frames - len(face_np), axis=0)
            face_np = np.concatenate([face_np, pad], axis=0)
        elif len(face_np) > frames:
            face_np = face_np[:frames]

        return face_np.astype("float32")

    logger.warning("视频人脸提取失败，请检查文件: %s", video_path)
    return np.array([], dtype="float32")

if __name__ == "__main__":
    video_path = r"../uploads/1.mp4"
    video = read_video(video_path)

    if video.shape == (75, 3, 224, 224):
        print("格式正确")
    else:
        print("格式错误")

    print("视频处理完成！输出形状 =", video.shape)
