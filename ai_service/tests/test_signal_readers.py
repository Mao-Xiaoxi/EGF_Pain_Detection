"""ECG/GSR 信号读取鲁棒性测试。"""

import importlib.util
from pathlib import Path

import pytest

_csv_reader_path = (
    Path(__file__).resolve().parents[1]
    / "app/core/EGF_model/utils/csv_reader.py"
)
_spec = importlib.util.spec_from_file_location("csv_reader", _csv_reader_path)
csv_reader = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(csv_reader)


def test_read_ecg_supports_tab_and_numeric_cast(tmp_path):
    signal_file = tmp_path / "ecg.tsv"
    signal_file.write_text("ecg\n1.0\nbad\n2.5\n", encoding="utf-8")

    values = csv_reader.read_ecg(signal_file)

    assert values.tolist() == [1.0, 2.5]


def test_read_gsr_rejects_missing_column(tmp_path):
    signal_file = tmp_path / "gsr.csv"
    signal_file.write_text("other\n1.0\n", encoding="utf-8")

    with pytest.raises(ValueError, match="缺少列"):
        csv_reader.read_gsr(signal_file)


def test_read_ecg_rejects_empty_numeric_column(tmp_path):
    signal_file = tmp_path / "ecg.csv"
    signal_file.write_text("ecg\nbad\n", encoding="utf-8")

    with pytest.raises(ValueError, match="没有有效数值"):
        csv_reader.read_ecg(signal_file)
