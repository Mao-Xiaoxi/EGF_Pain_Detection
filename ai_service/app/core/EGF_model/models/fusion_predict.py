"""
融合预测脚本
同时使用ECG、GSR和Facial三个模型进行预测，并融合结果
"""
import logging

import torch
import numpy as np
from .model import PainAttnNet, FacialVideoEncoder, get_facial_transform

# 解决ConfigParser导入冲突问题
import sys
from . import config_parser

# 将内置的parser模块替换为自己的config_parser模块
sys.modules['parser'] = config_parser

class FusionPainPredictor:
    """
    融合疼痛预测器
    结合ECG、GSR和Facial三个模型的预测结果
    """
    
    def __init__(self, ecg_model_path, gsr_model_path, facial_model_path, num_classes=5, device='cuda'):
        """
        初始化融合预测器
        
        Args:
            ecg_model_path: ECG模型权重文件路径
            gsr_model_path: GSR模型权重文件路径
            facial_model_path: Facial模型权重文件路径
            num_classes: 分类数量（默认5）
            device: 运行设备（'cpu' 或 'cuda'）
        """
        self.device = torch.device(device if torch.cuda.is_available() else 'cpu')
        self.num_classes = num_classes
        self.facial_transform = get_facial_transform()
        
        # 加载ECG模型
        self.ecg_model = PainAttnNet(num_classes=num_classes).to(self.device)
        self._load_model(self.ecg_model, ecg_model_path)
        self.ecg_model.eval()
        
        # 加载GSR模型
        self.gsr_model = PainAttnNet(num_classes=num_classes).to(self.device)
        self._load_model(self.gsr_model, gsr_model_path)
        self.gsr_model.eval()
        
        # 加载Facial模型
        self.facial_model = FacialVideoEncoder(num_classes=num_classes).to(self.device)
        self._load_model(self.facial_model, facial_model_path)
        self.facial_model.eval()

        logging.info(f"模型加载完成，使用设备: {self.device}")

    
    def _load_model(self, model, model_path):
        """加载模型权重"""
        try:
            checkpoint = torch.load(model_path, map_location=self.device,weights_only=False)
            # 处理不同格式的checkpoint
            if 'state_dict' in checkpoint:
                model.load_state_dict(checkpoint['state_dict'])
            else:
                model.load_state_dict(checkpoint)
            logging.info(f"成功加载模型: {model_path}")
        except Exception as e:
            logging.error(f"加载模型失败 {model_path}: {e}")
            raise
    
    def predict(self, ecg_data, gsr_data, facial_data, fusion_method='average'):
        """
        融合预测
        
        Args:
            ecg_data: ECG信号数据，形状为 (batch_size, 1, signal_length)的np.array
            gsr_data: GSR信号数据，形状为 (batch_size, 1, signal_length)的np.array
            facial_data: 面部视频帧数据，形状为 (batch_size, num_frames, 3, 224, 224)的np.array
            fusion_method: 融合方法，可选 'average'(平均), 'weighted'(加权), 'vote'(投票)
        
        Returns:
            dict: 包含预测结果的字典
                - 'fusion_pred': 融合后的预测类别
                - 'ecg_pred': ECG模型预测
                - 'gsr_pred': GSR模型预测
                - 'facial_pred': Facial模型预测
                - 'fusion_probs': 融合后的概率分布
                - 'ecg_probs': ECG模型概率
                - 'gsr_probs': GSR模型概率
                - 'facial_probs': Facial模型概率
        """
        # 数据预处理 - 确保输入是numpy数组，然后转换为张量
        if torch.is_tensor(ecg_data):
            ecg_data = ecg_data.cpu().numpy()
        if torch.is_tensor(gsr_data):
            gsr_data = gsr_data.cpu().numpy()
        if torch.is_tensor(facial_data):
            facial_data = facial_data.cpu().numpy()
        
        ecg_tensor = torch.from_numpy(ecg_data).float().to(self.device)
        gsr_tensor = torch.from_numpy(gsr_data).float().to(self.device)
        facial_tensor = torch.from_numpy(facial_data).float().to(self.device)
        
        with torch.no_grad():
            # ECG模型预测
            ecg_output = self.ecg_model(ecg_tensor)
            ecg_probs = torch.softmax(ecg_output, dim=1)
            ecg_pred = torch.argmax(ecg_probs, dim=1)
            
            # GSR模型预测
            gsr_output = self.gsr_model(gsr_tensor)
            gsr_probs = torch.softmax(gsr_output, dim=1)
            gsr_pred = torch.argmax(gsr_probs, dim=1)
            
            # Facial模型预测
            facial_output = self.facial_model(facial_tensor)
            facial_probs = torch.softmax(facial_output, dim=1)
            facial_pred = torch.argmax(facial_probs, dim=1)
            
            # 融合预测
            if fusion_method == 'average':
                # 平均融合
                fusion_probs = (ecg_probs + gsr_probs + facial_probs) / 3
                fusion_pred = torch.argmax(fusion_probs, dim=1)
                
            elif fusion_method == 'weighted':
                # 加权融合（可以根据模型性能调整权重）
                ecg_weight = 1/3
                gsr_weight = 1/3
                facial_weight = 1/3
                fusion_probs = ecg_weight * ecg_probs + gsr_weight * gsr_probs + facial_weight * facial_probs
                fusion_pred = torch.argmax(fusion_probs, dim=1)
                
            elif fusion_method == 'vote':
                # 投票融合
                fusion_pred = torch.mode(torch.stack([ecg_pred, gsr_pred, facial_pred]), dim=0).values
                fusion_probs = (ecg_probs + gsr_probs + facial_probs) / 3  # 投票时仍返回平均概率
                
            else:
                raise ValueError(f"不支持的融合方法: {fusion_method}")
        
        return {
            'fusion_pred': fusion_pred.cpu().numpy(),
            'ecg_pred': ecg_pred.cpu().numpy(),
            'gsr_pred': gsr_pred.cpu().numpy(),
            'facial_pred': facial_pred.cpu().numpy(),
            'fusion_probs': fusion_probs.cpu().numpy(),
            'ecg_probs': ecg_probs.cpu().numpy(),
            'gsr_probs': gsr_probs.cpu().numpy(),
            'facial_probs': facial_probs.cpu().numpy()
        }
    

    

    
    def predict_single(self, ecg_data, gsr_data, facial_data, fusion_method='average'):
        """
        预测单个样本
        
        Args:
            ecg_data: ECG信号数据，形状为 (1, signal_length)的np.array
            gsr_data: GSR信号数据，形状为 (1, signal_length)的np.array
            facial_data: 面部视频帧数据，形状为 (num_frames, 3, 224, 224) 的np.array
            fusion_method: 融合方法
        
        Returns:
            dict: 预测结果
        """
        # 确保输入是numpy数组
        if torch.is_tensor(ecg_data):
            ecg_data = ecg_data.cpu().numpy()
        if torch.is_tensor(gsr_data):
            gsr_data = gsr_data.cpu().numpy()
        if torch.is_tensor(facial_data):
            facial_data = facial_data.cpu().numpy()
        
        # 调整数据形状以匹配batch输入格式
        ecg_batch = ecg_data.reshape(1, 1, -1)
        gsr_batch = gsr_data.reshape(1, 1, -1)
        facial_batch = facial_data.reshape(1, *facial_data.shape)
        
        # 调用predict方法
        result = self.predict(ecg_batch, gsr_batch, facial_batch, fusion_method)
        
        # 提取单个结果
        return {k: v[0] if len(v.shape) > 0 else v for k, v in result.items()}
    
    def evaluate_fusion_weights(self, ecg_data_list, gsr_data_list, facial_data_list, true_labels, 
                                 weight_range=(0.1, 0.8), step=0.1):
        """
        评估不同融合权重的效果，找到最佳权重
        
        Args:
            ecg_data_list: ECG数据列表，每个元素形状为 (1, 1, signal_length)
            gsr_data_list: GSR数据列表，每个元素形状为 (1, 1, signal_length)
            facial_data_list: Facial数据列表，每个元素形状为 (1, num_frames, 3, 224, 224)
            true_labels: 真实标签
            weight_range: 权重范围
            step: 权重步长
        
        Returns:
            dict: 最佳权重和对应的准确率
        """
        best_acc = 0
        best_weights = {'ecg': 1/3, 'gsr': 1/3, 'facial': 1/3}
        
        # 遍历不同的ECG和GSR权重组合，Facial权重为 1 - ecg_weight - gsr_weight
        for ecg_weight in np.arange(weight_range[0], weight_range[1] + step, step):
            for gsr_weight in np.arange(weight_range[0], 1 - ecg_weight, step):
                facial_weight = 1 - ecg_weight - gsr_weight
                if facial_weight < weight_range[0]:
                    continue
                
                correct = 0
                total = len(true_labels)
                
                for ecg, gsr, facial, label in zip(ecg_data_list, gsr_data_list, facial_data_list, true_labels):
                    # 直接转换为张量
                    ecg_tensor = torch.from_numpy(ecg).float().to(self.device)
                    gsr_tensor = torch.from_numpy(gsr).float().to(self.device)
                    facial_tensor = torch.from_numpy(facial).float().to(self.device)
                    
                    with torch.no_grad():
                        ecg_output = self.ecg_model(ecg_tensor)
                        ecg_probs = torch.softmax(ecg_output, dim=1)
                        
                        gsr_output = self.gsr_model(gsr_tensor)
                        gsr_probs = torch.softmax(gsr_output, dim=1)
                        
                        facial_output = self.facial_model(facial_tensor)
                        facial_probs = torch.softmax(facial_output, dim=1)
                        
                        # 加权融合
                        fusion_probs = ecg_weight * ecg_probs + gsr_weight * gsr_probs + facial_weight * facial_probs
                        fusion_pred = torch.argmax(fusion_probs, dim=1).item()
                        
                        if fusion_pred == label:
                            correct += 1
                
                acc = correct / total
                print(f"ECG权重 {ecg_weight:.1f}, GSR权重 {gsr_weight:.1f}, Facial权重 {facial_weight:.1f}: 准确率 {acc:.4f}")
                
                if acc > best_acc:
                    best_acc = acc
                    best_weights = {'ecg': ecg_weight, 'gsr': gsr_weight, 'facial': facial_weight}
        
        print(f"\n最佳权重: ECG={best_weights['ecg']:.1f}, GSR={best_weights['gsr']:.1f}, Facial={best_weights['facial']:.1f}, 最佳准确率: {best_acc:.4f}")
        return {'best_weights': best_weights, 'best_accuracy': best_acc}