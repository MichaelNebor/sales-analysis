"""Run every notebook in order on the raw Excel file. Usage: python run_all.py

Prerequisite: download online_retail_II.xlsx from https://archive.ics.uci.edu/dataset/502/online+retail+ii and
place it in data/raw/ (or set RETAIL_XLSX to its path). Takes about one minute once the Excel file has been cached (add about a minute the first time).
"""
import pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent
NOTEBOOKS = ["01_cleaning_and_data_issues", "02_sales_and_concentration", "03_revenue_bridge",
             "04_unidentified_sales", "05_customer_types_and_frequency", "06_cross_sell",
             "07_revenue_contraction_diagnostics", "08_growth_plan", "09_call_lists",
             "10_why_customers_buy_less", "11_price_volume_mix"]

sys.path.insert(0, str(ROOT / "src"))
import sales_data as sd
if not sd.RAW_XLSX.exists():
    sys.exit(f"Missing {sd.RAW_XLSX}.\nDownload online_retail_II.xlsx from https://archive.ics.uci.edu/dataset/502/online+retail+ii and put it in data/raw/.")

for name in NOTEBOOKS:
    print(f"running {name} ...", flush=True)
    subprocess.run([sys.executable, "-m", "jupyter", "nbconvert", "--to", "notebook", "--execute", "--inplace",
                    f"{name}.ipynb"], cwd=ROOT / "notebooks", check=True)
print("done. Tables are in outputs/tables and charts in outputs/images.")
