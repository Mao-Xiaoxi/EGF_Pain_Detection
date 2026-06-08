"""视频中人脸检测与裁剪。"""

import os
import cv2
import torch
import glob
import tempfile
from torchvision import transforms
from PIL import Image
import numpy as np
from insightface.app import FaceAnalysis


BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def align_face_by_kps(img, kps, target_size=(224, 224)):
    """
    基于5个关键点对齐人脸

    参数:
        img: 原始图像（BGR格式）
        kps: 5个关键点坐标 (5, 2)
        target_size: 目标尺寸 (height, width)

    返回:
        对齐后的人脸图像（BGR格式）
    """
    # 标准人脸模板（基于112x112图像）
    template_kps = np.array([
        [38.2946, 51.6963],  # 左眼
        [73.5318, 51.5014],  # 右眼
        [56.0252, 71.7366],  # 鼻子
        [41.5493, 92.3655],  # 左嘴角
        [70.7299, 92.2041]  # 右嘴角
    ], dtype=np.float32)

    # 缩放到目标尺寸
    scale_h = target_size[0] / 112.0
    scale_w = target_size[1] / 112.0
    template_kps[:, 0] *= scale_w
    template_kps[:, 1] *= scale_h

    try:
        # 计算仿射变换矩阵
        transform_matrix = cv2.estimateAffinePartial2D(
            kps.astype(np.float32),
            template_kps
        )[0]

        # 应用仿射变换
        aligned_face = cv2.warpAffine(
            img,
            transform_matrix,
            target_size,
            flags=cv2.INTER_LINEAR,
            borderMode=cv2.BORDER_CONSTANT,
            borderValue=(0, 0, 0)
        )

        return aligned_face
    except Exception as e:
        print(f"对齐失败: {e}")
        return None


def extract_faces(video_path, output_dir, start_time=2.0, end_time=5.0):
    """
    从视频中提取指定时间的人脸图片

    参数:
        video_path: 视频文件路径
        output_dir: 输出目录
        start_time: 开始时间（秒）
        end_time: 结束时间（秒）

    返回:
        aligned_faces_dir: 对齐人脸图片目录，如果失败则返回None
    """
    # 创建输出目录
    aligned_faces_dir = os.path.join(output_dir, "aligned_faces")
    temp_dir = os.path.join(output_dir, "temp")
    os.makedirs(aligned_faces_dir, exist_ok=True)
    os.makedirs(temp_dir, exist_ok=True)

    cap = cv2.VideoCapture(video_path)

    if not cap.isOpened():
        print("无法打开视频文件")
        return None

    # 获取视频信息
    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    # 计算起始和结束帧
    start_frame = int(fps * start_time)
    end_frame = int(fps * end_time)

    print(f"视频信息: FPS={fps:.2f}, 分辨率={width}x{height}")
    print(f"提取帧范围: {start_frame} - {end_frame}")

    # 定位到起始帧
    cap.set(cv2.CAP_PROP_POS_FRAMES, start_frame)

    frame_idx = 0
    saved_frames = 0

    # 提取帧到临时目录
    while True:
        ret, frame = cap.read()
        current_frame = start_frame + frame_idx

        if not ret or current_frame >= end_frame:
            break

        # 保存原始帧（BGR格式）
        filename = f"frame_{current_frame:06d}.jpg"
        filepath = os.path.join(temp_dir, filename)
        cv2.imwrite(filepath, frame)
        saved_frames += 1
        frame_idx += 1

    cap.release()
    print(f"已保存 {saved_frames} 帧到临时目录")

    # 初始化FaceAnalysis应用
    print("初始化InsightFace...")
    app = FaceAnalysis(providers=["CUDAExecutionProvider", "CPUExecutionProvider"])
    app.prepare(ctx_id=0, det_size=(640, 640))

    # 处理人脸检测和对齐
    success_count = 0
    fail_count = 0
    multi_face_count = 0

    # 获取所有图片文件并排序
    image_files = sorted([f for f in os.listdir(temp_dir) if f.endswith(('.jpg', '.png', '.jpeg'))])

    print(f"开始处理 {len(image_files)} 张图片...")

    for file in image_files:
        file_path = os.path.join(temp_dir, file)
        img = cv2.imread(file_path)

        if img is None:
            print(f"无法读取图片: {file}")
            fail_count += 1
            continue

        # 转换为RGB供InsightFace使用
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

        # 检测人脸
        faces = app.get(img_rgb)

        if len(faces) == 0:
            print(f"{file}: 未检测到人脸")
            fail_count += 1
            continue
        elif len(faces) > 1:
            print(f"ℹ{file}: 检测到 {len(faces)} 张人脸，使用第一张")
            multi_face_count += 1

        # 使用第一张人脸
        face = faces[0]

        bbox = face.bbox.astype(int)  # 边界框坐标
        kps = face.kps  # 关键点坐标 (5, 2)

        # 传入BGR格式的图像进行对齐
        aligned_face = align_face_by_kps(img, kps, target_size=(224, 224))

        if aligned_face is None:
            print(f"{file}: 人脸对齐失败")
            fail_count += 1
            continue

        output_filename = f"aligned_{file}"
        output_filepath = os.path.join(aligned_faces_dir, output_filename)

        cv2.imwrite(output_filepath, aligned_face)
        success_count += 1

        if success_count % 10 == 0:
            print(f"已成功处理 {success_count} 张人脸")

    # print(f"\n处理完成!")
    # print(f"  - 总帧数: {saved_frames}")
    # print(f"  - 成功提取对齐人脸: {success_count}")
    # print(f"  - 检测失败: {fail_count}")
    # print(f"  - 多张人脸帧: {multi_face_count}")
    # print(f"  - 保存位置: {aligned_faces_dir}")

    if success_count == 0:
        print("警告：没有成功提取任何人脸！")
        return None

    return aligned_faces_dir


def extract_face_tensors(video_path, target_size=(224, 224), start_time=2.0, end_time=5.0):
    """
    从视频中提取指定时间范围内的人脸图片并转换为张量

    参数:
        video_path: 视频文件路径
        target_size: 目标图像大小 (height, width)
        start_time: 开始时间（秒）
        end_time: 结束时间（秒）
    返回:
        tensor: 人脸图像张量, 形状为 (num_frames, 3, height, width)
        如果处理失败则返回None
    """
    # 创建临时目录
    with tempfile.TemporaryDirectory() as temp_dir:
        print(f"临时目录: {temp_dir}")

        # 提取对齐的指定时间对齐人脸图片（BGR）
        print("使用提取指定时间图片...")
        faces_dir = extract_faces(video_path, temp_dir, start_time, end_time)

        if faces_dir is None:
            print("图片提取失败")
            return None

        # 获取所有对齐的人脸图片
        face_files = sorted(glob.glob(os.path.join(faces_dir, "*.jpg")))

        print(f"提取到 {len(face_files)} 张人脸图片")


        # 定义图像预处理
        transform = transforms.Compose([
            transforms.Resize(target_size),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
        ])

        # 加载人脸图片并转换为张量
        face_tensors = []

        for face_file in face_files:
            try:
                # 加载图片，转换到RGB
                img = Image.open(face_file).convert('RGB')
                # 应用预处理
                img_tensor = transform(img)
                face_tensors.append(img_tensor)

            except Exception as e:
                print(f"处理图片 {face_file} 时出错: {e}")


        # 堆叠所有张量
        video_tensor = torch.stack(face_tensors)

        return video_tensor


# 使用示例
if __name__ == "__main__":
    # 输入视频路径
    video_file = r"../uploads/1.mp4"

    # 提取人脸张量
    face_tensor = extract_face_tensors(
        video_file,
        target_size=(224, 224),
        start_time=2.0,
        end_time=5.0
    )

    if face_tensor is not None:
        print(f"\n最终人脸张量信息:")
        print(f"  形状: {face_tensor.shape}")
        print(f"  数据类型: {face_tensor.dtype}")
        print(f"  设备: {face_tensor.device}")
        print(f"  帧数: {face_tensor.shape[0]}")
        print(f"  通道数: {face_tensor.shape[1]}")
        print(f"  高度: {face_tensor.shape[2]}")
        print(f"  宽度: {face_tensor.shape[3]}")

        # 可选：保存第一帧作为预览
        # from torchvision.utils import save_image
        # save_image(face_tensor[0], "face_frame_0.png")
    else:
        print("人脸张量提取失败")