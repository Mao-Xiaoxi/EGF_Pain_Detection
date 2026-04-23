from .fusion_predict import FusionPainPredictor
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

class PainPredictor:
    """
    疼痛预测模型
    支持单样本预测/多样本批量预测、健康检测
    """
    def __init__(self, device=None):
        self.model = FusionPainPredictor(
            ecg_model_path=os.path.join(BASE_DIR,"../pt/ecg_model_best.pth"),
            gsr_model_path=os.path.join(BASE_DIR,"../pt/gsr_model_best.pth"),
            facial_model_path=os.path.join(BASE_DIR,"../pt/facial_video_encoder.pth"),
            num_classes=5,
            device=device
        )

    def predict(self, video_path, ecg_csv_path, gsr_csv_path,fusion_method):
        """
        单样本预测，输出一行疼痛等级和各等级预测概率
        Args:
            video_path:视频文件路径
            ecg_csv_path:ecg文件路径
            gsr_csv_path:gsr文件路径
            fusion_method:融合方法，可选 'average'(平均), 'weighted'(加权), 'vote'(投票)
        """
        from ..utils.csv_reader import read_ecg, read_gsr
        from ..utils.video_reader import read_video

        ecg = read_ecg(ecg_csv_path)
        gsr = read_gsr(gsr_csv_path)
        video = read_video(video_path)

        result = self.model.predict_single(ecg, gsr, video, fusion_method)
        return {
            "pain_level": int(result["fusion_pred"]),
            "prob": [round(float(p), 3) for p in result["fusion_probs"]]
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
                fusion_method=sample.get("fusion_method")
            )
            res["sample_id"] = sample.get("id", "unknown")
            results.append(res)
        return results
