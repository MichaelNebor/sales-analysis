"""Small checks on the cleaning rules. Run with: python -m pytest tests (needs the raw Excel in data/raw/)."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
import sales_data as sd
import pytest

pytestmark = pytest.mark.skipif(not sd.RAW_XLSX.exists(), reason="raw data not downloaded")

def test_overlap_removed():
    df = sd.load_lines()
    assert df.InvoiceDate.min() >= __import__("pandas").Timestamp("2009-12-01")
    assert len(df) == 1_044_848

def test_combining_lines_keeps_revenue():
    df = sd.load_lines()
    out = sd.combine_repeated_lines(df)
    assert abs((out.Quantity * out.Price).sum() - (df.Quantity * df.Price).sum()) < 0.01

def test_periods_are_twelve_months():
    for a, b in (sd.PRIOR, sd.CURRENT):
        assert (__import__("pandas").Timestamp(b) - __import__("pandas").Timestamp(a)).days in (365, 366)
