"""ECG/GSR CSV 信号读取与预处理。"""

import pandas as pd

def read_ecg(csv_path):
    df = pd.read_csv(csv_path, sep="\t")
    return df["ecg"].values.astype("float32")

def read_gsr(csv_path):
    df = pd.read_csv(csv_path, sep="\t")
    return df["gsr"].values.astype("float32")