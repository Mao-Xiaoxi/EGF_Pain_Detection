from models import PainPredictor

# 加载模型
model = PainPredictor()

# 单样本预测
print("开始单样本预测...\n")

result = model.predict(
    video_path="data/1.mp4",
    ecg_csv_path="data/2.csv",
)
# 输出结果
print("预测疼痛等级:", result["pain_level"])
print("概率分布:", result["prob"])

print("\n")

# 多样本预测
sample_list = [
    {
        "id": "样本1",
        "video": "data/1.mp4",
        "ecg": "data/2.csv",
        "gsr": "data/2.csv"
    },
    {
        "id": "样本2",
        "video": "data/1.mp4",
        "ecg": "data/2.csv",
        "gsr": "data/2.csv"
    },
]

print("开始多样本预测...\n")
results = model.batch_predict(sample_list)

# 输出结果
for res in results:
    print(f"[{res['sample_id']}] 预测疼痛等级: {res['pain_level']}\n 概率分布: {res['prob']}")