"""Monthly net product revenue for sales with and without a Customer ID, current year against prior year.

Writes outputs/tables/noid_monthly_revenue.csv and outputs/images/noid_monthly_revenue.png.
Run after the data are cached (python run_all.py, or any notebook, creates the cache).
Totals tie to the revenue bridge: no-ID 1,062,565 (prior) and 1,403,403 (current).
"""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import sales_data as sd

d = sd.prepare(sd.combine_repeated_lines(sd.load_lines()))
d = d[d.is_product]
d = d[(d.InvoiceDate >= "2009-12-01") & (d.InvoiceDate < "2011-12-01")].copy()
d["month"] = d.InvoiceDate.dt.to_period("M")
g = d.groupby(["month", "has_id"]).revenue.sum().unstack()
g.columns = ["no_id_revenue", "identified_revenue"]
g.round(2).to_csv(ROOT / "outputs/tables/noid_monthly_revenue.csv")

# Quarterly change against the same quarter a year earlier, identified and no-ID (used in the README)
q = pd.DataFrame({"prior_identified": g.iloc[:12].identified_revenue.values.reshape(4, 3).sum(1), "current_identified": g.iloc[12:].identified_revenue.values.reshape(4, 3).sum(1),
                  "prior_no_id": g.iloc[:12].no_id_revenue.values.reshape(4, 3).sum(1), "current_no_id": g.iloc[12:].no_id_revenue.values.reshape(4, 3).sum(1)},
                 index=["Dec to Feb", "Mar to May", "Jun to Aug", "Sep to Nov"])
q["identified_change"] = q.current_identified / q.prior_identified - 1
q["no_id_change"] = q.current_no_id / q.prior_no_id - 1
q.round(4).to_csv(ROOT / "outputs/tables/identified_vs_no_id_by_quarter.csv")

prior, cur = g.iloc[:12] / 1000, g.iloc[12:] / 1000
assert abs(g.iloc[:12].no_id_revenue.sum() - 1062564.94) < 1 and abs(g.iloc[12:].no_id_revenue.sum() - 1403402.86) < 1
months = ["Dec", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov"]
fig, ax = plt.subplots(figsize=(10.1, 4.3), dpi=100)
ax.plot(months, prior.no_id_revenue.values, color="#8a8f98", lw=2.2, marker="o", ms=4, label="Prior year (Dec 2009 to Nov 2010)")
ax.plot(months, cur.no_id_revenue.values, color="#2a6fdb", lw=2.6, marker="o", ms=4, label="Current year (Dec 2010 to Nov 2011)")
ax.set_ylabel("No-ID net product revenue (£K)")
ax.grid(color="#e3e5e8"); ax.set_axisbelow(True)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
ax.legend(frameon=False, loc="upper left", fontsize=10)
fig.tight_layout()
fig.savefig(ROOT / "outputs/images/noid_monthly_revenue.png")
print("wrote noid_monthly_revenue.csv and .png")
