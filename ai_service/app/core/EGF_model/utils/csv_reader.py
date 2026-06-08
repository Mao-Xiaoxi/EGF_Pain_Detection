"""ECG/GSR 表格信号读取与预处理。"""

import pandas as pd


def _read_signal(csv_path, column):
    """读取指定信号列，兼容逗号、制表符等常见分隔符。"""
    last_error = None
    df = None
    for sep in ("\t", ",", ";"):
        try:
            candidate = pd.read_csv(csv_path, sep=sep)
        except Exception as exc:
            last_error = exc
            continue
        if column in candidate.columns:
            df = candidate
            break

    if df is None:
        if last_error:
            raise ValueError(f"无法读取信号文件 {csv_path}: {last_error}") from last_error
        raise ValueError(f"信号文件缺少列: {column}")

    if column not in df.columns:
        raise ValueError(f"信号文件缺少列: {column}")

    values = pd.to_numeric(df[column], errors="coerce").dropna().values.astype("float32")
    if len(values) == 0:
        raise ValueError(f"信号列 {column} 没有有效数值")
    return values


def read_ecg(csv_path):
    """读取 ECG 信号列。"""
    return _read_signal(csv_path, "ecg")


def read_gsr(csv_path):
    """读取 GSR 信号列。"""
    return _read_signal(csv_path, "gsr")
