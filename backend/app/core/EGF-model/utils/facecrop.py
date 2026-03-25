import os
import cv2
import torch
import subprocess
import glob
import tempfile
import shutil
import numpy as np
from torchvision import transforms
from PIL import Image
import re

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def extract_faces_with_openface(video_path, output_dir):
    """
    使用OpenFace从视频中提取对齐的人脸图片

    参数:
        video_path: 视频文件路径
        output_dir: 输出目录

    返回:
        aligned_faces_dir: 对齐人脸图片目录，如果失败则返回None
    """
    try:
        # OpenFace路径（根据您的实际路径修改）
        openface_path = os.path.join(BASE_DIR,"../OpenFace_2.2.0_win_x64/FeatureExtraction.exe")

        # 创建OpenFace输出目录
        openface_out_dir = os.path.join(output_dir, "openface_output")
        os.makedirs(openface_out_dir, exist_ok=True)

        # 构建OpenFace命令 - 提取对齐的人脸图片
        cmd = [
            openface_path,
            '-f', video_path,
            '-out_dir', openface_out_dir,
            '-simalign',  # 提取对齐的人脸
            '-simsize', '224',  # 设置对齐人脸大小为224x224
            '-format_aligned', 'jpg',  # 输出格式为jpg
            '-nobadaligned',  # 不输出检测失败的帧
        ]

        print(f"执行OpenFace命令: {' '.join(cmd)}")

        # 执行命令
        result = subprocess.run(cmd, capture_output=True, text=True)

        if result.returncode != 0:
            print(f"OpenFace处理失败: {result.stderr}")
            return None

        # 获取视频文件名（不含扩展名）
        video_basename = os.path.splitext(os.path.basename(video_path))[0]

        # 查找对齐的人脸图片目录（格式：视频名_aligned）
        aligned_dir = os.path.join(openface_out_dir, f"{video_basename}_aligned")

        if os.path.exists(aligned_dir):
            print(f"找到对齐人脸目录: {aligned_dir}")
            return aligned_dir
        else:
            # 如果找不到特定格式的目录，尝试查找所有可能的对齐目录
            possible_aligned_dirs = glob.glob(os.path.join(openface_out_dir, "*_aligned"))
            if possible_aligned_dirs:
                print(f"找到对齐人脸目录: {possible_aligned_dirs[0]}")
                return possible_aligned_dirs[0]

            # 有时候OpenFace会在输出目录直接存放对齐图片
            aligned_files = glob.glob(os.path.join(openface_out_dir, "*.jpg"))
            if aligned_files:
                print(f"在输出目录找到对齐图片")
                return openface_out_dir
            else:
                print(f"未找到对齐的人脸图片")
                return None

    except Exception as e:
        print(f"OpenFace处理出错: {str(e)}")
        return None


def extract_frame_number(filename):
    """
    从OpenFace输出的文件名中提取帧号

    支持格式:
    - frame_det_00_000001.jpg
    - frame_000001.jpg
    - 000001.jpg
    """
    # 尝试匹配 frame_det_00_000001.jpg 格式
    match = re.search(r'(\d+)\.jpg$', filename)
    if match:
        return int(match.group(1))

    # 如果匹配失败，返回0
    return 0


def extract_face_tensors_with_openface(video_path, target_size=(224, 224), start_time=2.0, end_time=5.0):
    """
    使用OpenFace从视频中提取指定时间范围内的人脸图片并转换为张量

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

        # 1. 使用OpenFace提取对齐的人脸图片
        print("使用OpenFace提取对齐人脸图片...")
        aligned_faces_dir = extract_faces_with_openface(video_path, temp_dir)

        if aligned_faces_dir is None:
            print("OpenFace人脸提取失败")
            return None

        # 2. 获取所有对齐的人脸图片
        face_files = sorted(glob.glob(os.path.join(aligned_faces_dir, "*.jpg")))

        # 如果没有找到jpg，尝试png
        if len(face_files) == 0:
            face_files = sorted(glob.glob(os.path.join(aligned_faces_dir, "*.png")))

        if len(face_files) == 0:
            print(f"在目录 {aligned_faces_dir} 中未找到对齐的人脸图片")
            return None

        print(f"OpenFace提取到 {len(face_files)} 张人脸图片")
        print(f"第一张图片: {os.path.basename(face_files[0])}")
        print(f"最后一张图片: {os.path.basename(face_files[-1])}")

        # 3. 获取视频信息以确定时间范围对应的帧
        cap = cv2.VideoCapture(video_path)
        if cap.isOpened():
            fps = cap.get(cv2.CAP_PROP_FPS)
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            cap.release()

            start_frame = int(start_time * fps)
            end_frame = int(end_time * fps)

            print(f"视频FPS: {fps}")
            print(f"目标时间范围: {start_time}-{end_time}秒, 对应帧范围: {start_frame}-{end_frame}")
        else:
            print("无法打开视频获取FPS信息，将使用所有提取的人脸")
            start_frame = 0
            end_frame = float('inf')

        # 4. 定义图像预处理
        transform = transforms.Compose([
            transforms.Resize(target_size),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
        ])

        # 5. 加载人脸图片并转换为张量
        face_tensors = []
        frame_numbers = []  # 用于记录提取的帧号

        for face_file in face_files:
            # 从文件名提取帧号
            filename = os.path.basename(face_file)
            frame_num = extract_frame_number(filename)

            # 检查是否在目标时间范围内
            if start_frame <= frame_num < end_frame:
                try:
                    # 加载图片
                    img = Image.open(face_file).convert('RGB')

                    # 应用预处理
                    img_tensor = transform(img)
                    face_tensors.append(img_tensor)
                    frame_numbers.append(frame_num)

                except Exception as e:
                    print(f"处理图片 {face_file} 时出错: {e}")

        if len(face_tensors) == 0:
            print(f"在目标时间范围内（帧 {start_frame}-{end_frame}）未找到人脸图片")
            print(
                f"可用的帧号范围: {extract_frame_number(os.path.basename(face_files[0]))} - {extract_frame_number(os.path.basename(face_files[-1]))}")
            return None

        # 堆叠所有张量
        video_tensor = torch.stack(face_tensors)

        print(f"\n成功提取人脸张量:")
        print(f"  形状: {video_tensor.shape}")
        print(f"  目标时间范围内的人脸帧数: {len(face_tensors)}")
        print(f"  提取的帧号: {frame_numbers[0]} - {frame_numbers[-1]}")

        return video_tensor


def extract_face_tensors_batch(video_paths, output_file=None, target_size=(224, 224), start_time=2.0, end_time=5.0):
    """
    批量处理多个视频，提取人脸张量

    参数:
        video_paths: 视频路径列表
        output_file: 输出文件路径（可选）
        target_size: 目标图像大小
        start_time: 开始时间
        end_time: 结束时间

    返回:
        dict: 视频路径到人脸张量的映射
    """
    results = {}

    for i, video_path in enumerate(video_paths):
        print(f"\n{'=' * 50}")
        print(f"处理视频 {i + 1}/{len(video_paths)}: {video_path}")
        print(f"{'=' * 50}")

        tensor = extract_face_tensors_with_openface(
            video_path,
            target_size=target_size,
            start_time=start_time,
            end_time=end_time
        )

        if tensor is not None:
            results[video_path] = tensor

            # 如果指定了输出文件，保存张量
            if output_file:
                video_name = os.path.splitext(os.path.basename(video_path))[0]
                save_path = f"{output_file}_{video_name}.pt"
                torch.save(tensor, save_path)
                print(f"张量已保存到: {save_path}")

    return results


# 使用示例
if __name__ == "__main__":
    # 输入视频路径
    video_file = r"../uploads/1.mp4"

    # 提取人脸张量
    face_tensor = extract_face_tensors_with_openface(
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

    # 批量处理示例
    # video_list = [
    #     r"path/to/video1.mp4",
    #     r"path/to/video2.mp4",
    # ]
    # results = extract_face_tensors_batch(video_list, output_file="batch_result")