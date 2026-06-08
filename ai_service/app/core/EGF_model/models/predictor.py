"""疼痛预测封装：整合 ECG/GSR/视频多模态推理。"""

import os

from .fusion_predict import FusionPainPredictor

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_FUSION_METHOD = "average"


class PainPredictor:
    """
    疼痛预测模型
    支持单样本预测/多样本批量预测、健康检测
    """
    def __init__(self, device=None):
        self.model = FusionPainPredictor(
            ecg_model_path=os.path.join(BASE_DIR, "../pt/ecg_model_best.pth"),
            gsr_model_path=os.path.join(BASE_DIR, "../pt/gsr_model_best.pth"),
            facial_model_path=os.path.join(BASE_DIR, "../pt/facial_video_encoder.pth"),
            num_classes=5,
            device=device
        )

    @staticmethod
    def _validate_modalities(ecg, gsr, video):
        """在进入模型前检查三模态数据，给调用方返回明确错误。"""
        if ecg.size == 0:
            raise ValueError("ECG 信号为空或无法读取")
        if gsr.size == 0:
            raise ValueError("GSR 信号为空或无法读取")
        if video.size == 0:
            raise ValueError("视频未提取到有效人脸帧")

    def predict(self, video_path, ecg_csv_path, gsr_csv_path, fusion_method):
        """
        单样本预测，输出详细的疼痛等级和各模型预测概率
        Args:
            video_path:视频文件路径
            ecg_csv_path:ecg文件路径
            gsr_csv_path:gsr文件路径
            fusion_method:融合方法，可选 'average'(平均), 'weighted'(加权), 'vote'(投票)
        Returns:
            dict: 包含详细预测结果
                - pain_level: 融合后的最终疼痛等级 (0-4)
                - prob: 融合后的各类别概率分布
                - fusion_method: 使用的融合方法
                - details: 各子模型的详细预测结果
        """
        from ..utils.csv_reader import read_ecg, read_gsr
        from ..utils.video_reader import read_video

        ecg = read_ecg(ecg_csv_path)
        gsr = read_gsr(gsr_csv_path)
        video = read_video(video_path)
        self._validate_modalities(ecg, gsr, video)

        ecg_batch = ecg.reshape(1, 1, -1)
        gsr_batch = gsr.reshape(1, 1, -1)
        video_batch = video.reshape(1, *video.shape)

        result = self.model.predict(ecg_batch, gsr_batch, video_batch, fusion_method)
        return {
            "pain_level": int(result["fusion_pred"][0]),
            "prob": [round(float(p), 3) for p in result["fusion_probs"][0]],
            "fusion_method": fusion_method,
            "details": {
                "ecg": {
                    "pain_level": int(result["ecg_pred"][0]),
                    "prob": [round(float(p), 3) for p in result["ecg_probs"][0]]
                },
                "gsr": {
                    "pain_level": int(result["gsr_pred"][0]),
                    "prob": [round(float(p), 3) for p in result["gsr_probs"][0]]
                },
                "facial": {
                    "pain_level": int(result["facial_pred"][0]),
                    "prob": [round(float(p), 3) for p in result["facial_probs"][0]]
                }
            }
        }

    def batch_predict(self, sample_list):
        """
        多样本批量预测
        """
        results = []
        for sample in sample_list:
            res = self.predict(
                video_path=sample["video"],
                ecg_csv_path=sample["ecg"],
                gsr_csv_path=sample.get("gsr"),
                fusion_method=sample.get("fusion_method", DEFAULT_FUSION_METHOD)
            )
            res["sample_id"] = sample.get("id", "unknown")
            results.append(res)
        return results
