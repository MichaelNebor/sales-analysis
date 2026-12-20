# Commercial diligence on a B2B wholesaler: where is revenue going, and what is it worth to fix?

**Read the write-up:** [`docs/Sales_Analysis_Guide.pdf`](docs/Sales_Analysis_Guide.pdf) is a complete guide to what the project found and how, written for someone who has not seen the data. The data is the public [Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii) set from the UCI Machine Learning Repository.

A mock commercial-diligence analysis of a UK online gift wholesaler, using the public *Online Retail II* data (about 1.04 million invoice lines, Dec 2009 to Dec 2011). It asks the question an investor would ask before buying: **revenue is flat, so what is moving underneath, and which levers are worth pursuing?**

## The answer in one page

- **Reported growth hides a decline in the customers we can see.** Last twelve months (Dec 2010 to Nov 2011) product revenue was **£9.35M, up 1.8%** from £9.19M, but identified-customer revenue **fell £178K** (£8.13M to £7.95M). The growth came from sales with no Customer ID (+£0.34M). Those sales are not missing IDs on wholesale accounts: the same products sell at about double the trade price, in large batch invoices entered on weekdays (notebook 04). They look like a separate retail-priced stream, but the data cannot name the channel.
- **Underneath, £3.1M of declines are offset by £2.9M of gains.** Existing customers buying less: -£2.06M; customers who stopped: -£1.03M; new or returning customers +£1.41M; expansion +£1.50M. Of the 4,229 identified customers in the prior year, 64% bought again. Net revenue retention is 80% and gross revenue retention is 62%.
- **Customers are ordering less often, not buying cheaper goods.** Among identified customers the average order is flat (£460 to £468) while orders per customer fell 4.3%. For the 2,708 customers who bought in both years, orders per customer fell 8.4% and the average order rose 1.6% (notebook 05). Within the £2.06M of contraction, fewer orders explain **85%** and smaller orders 23% (notebook 07). By quarter, identified revenue ran 13% and 8% below the prior year in Dec to Feb and Mar to May, then 5% and 4% above it in Jun to Aug and Sep to Nov, while no-ID sales grew in all four quarters (`scripts/noid_monthly_chart.py`). Among customers who ordered in a quarter a year earlier, the share who ordered again was 46%, 48%, 48% and 55%, so the shortfall was in the first half and narrowed in the second, with no step in any month (notebook 10).
- **Price, volume and mix.** Identified revenue fell 2.2% (£8.13M to £7.95M). Units fell **9.3%**, the same products sold for about **3% less** (−2.5% of prior revenue, £205K), and a shift toward higher-priced products added back +9.6% (£781K). So the decline is a volume problem that mix is hiding, and the mix offset should not be assumed to continue (notebook 11).
- **Retention metrics hide more.** 163 customers still buy but have cut spending by more than 80%. They account for **£537K, 26% of the contraction**, and counting them as lost cuts logo retention from 64% to 60%.
- **Not a concentration story.** The top 20 customers are 23% of identified revenue and the largest is 3%. The 3 largest decliners are 10% of the contraction and the 20 largest 27%.
- **A small regular core carries most of the revenue, and it is held level by replacement.** 14% of identified customers (the regular ones) produce 58% of revenue. Of the 626 who were regular last year, 49% still are, and they spent £4.87M then and £3.83M now. **£887K of that £1.05M shortfall is from customers who kept buying but bought less**, only £158K (15%) from customers who stopped (notebook 05). The count of regular customers is roughly steady because 296 others joined. The definition (a median gap of 45 days or less and 6 or more order days) is a convention; revenue kept stays between 78% and 84% under six definitions.
- **A churn model was dropped for a simple rule.** A model that ranks customers by how likely they are to fall to half or less of their orders in the same months last year beat counting recent orders by only about 0.03 AUC. A rule that flags regular customers running at half of last year's pace caught 56% of the revenue lost in the backtest (61% of those flagged did fall, against 25% of the others). The data (two years) limits any model that predicts ahead of time.
- **Cross-sell is real but small.** About **£84K** of added revenue in the base case (1.0% of identified revenue). About 14% of customers who buy the first product but not the second buy it on their own within a year, so the base case needs a recommendation to raise adoption to about 36%, 2.6 times the natural rate; the high case (4.2 times) is not credible (notebook 06, section 5b). A one-quarter 50/50 pilot could only detect a lift of about 18% in revenue per eligible customer, against a base effect of about 1%, so as designed it is too small to measure the effect.
- **Four call lists were built, with the evidence beside each** (notebook 09). Protect (98 regular customers with the fewest recent orders; 58% of the same list at 1 June 2011 then fell to half or less, against 30% of all, about twice the base rate), Win back (104 lapsed regular customers), Sell more (100 customers who buy a top product but not its usual companion) and Develop (100 occasional customers closest to becoming regular; 36% of last year's equivalent top 100 became regular, against 7.8%). The list files contain customer IDs and are not in this repo.
- **Concentration is spread and stable.** 235 customers (5.5%) make half of identified revenue; 7 of last year's top 10 are still in the top 10; the top 20 fell 10.3% while everyone else was flat (notebook 02).
- **Sized levers total about £220K of revenue in the base case (2.4%), £106K low and £381K high, after a 25% overlap haircut.** At an **assumed** 40% to 60% gross margin that is about **£88K to £132K of gross profit**. Gross profit is not EBITDA and the data has no costs.
- **So what.** The levers are worth pursuing but small next to the £2.1M of contraction. Management should recover existing accounts and find out why purchase frequency is falling before underwriting growth. The data cannot say *why* (a lost contract, a competitor, stock-outs): that takes account interviews at the largest decliners and fixing Customer ID capture.

| Lever (base case) | Revenue | Gross profit at 50% (assumed) | First step |
|---|---|---|---|
| Recover contraction at the 20 largest decliners (pool £557K) | £111K | £56K | Account reviews |
| Win back lost customers (pool £1.03M) | £52K | £26K | Re-engagement campaign |
| Cross-sell companion products | £84K | £42K | 50/50 pilot on a sensitive metric |
| Restore core customers running at half pace (measured shortfall £234K annualized, 46 accounts) | £47K | £23K | Account reviews at the flagged customers |

The core-restoration pool is a measured shortfall (six months against the same months last year, doubled), not a forecast, and outreach cost is not assumed; the break-even cost per contacted account is shown in notebook 08. Rates behind the sizing (10/20/30% of contraction recovered, 2/5/10% of lost revenue won back, and so on) are assumptions, set out in notebook 08. Change them there.

![Bridge](outputs/images/revenue_bridge.png)

## How to run it (every notebook runs on its own)

1. Download *Online Retail II* from UCI (https://archive.ics.uci.edu/dataset/502/online+retail+ii) and put `online_retail_II.xlsx` in `data/raw/`. The data is not in this repo.
2. `pip install -r requirements.txt`
3. Open any notebook in `notebooks/`, or run everything with `python run_all.py` (about 1 to 3 minutes).

Each notebook starts from the original Excel file through one shared loader (`src/sales_data.py`), states which filters it applies and why, and writes its tables to `outputs/tables/` and charts to `outputs/images/`. Notebooks 08 (the growth plan), 09 (call lists) and 10 (why customers buy less) are the exceptions: 10 reads the bridge table from notebook 03, 08 reads the tables written by notebooks 03, 05 and 06, and 09 reads two tables from notebooks 05 and 06, so run those first (`run_all.py` does).

| Notebook | Question |
|---|---|
| `01_cleaning_and_data_issues` | What is wrong with the data, how much does each issue matter, and how is it handled? |
| `02_sales_and_concentration` | How big is the business, how seasonal, how concentrated? |
| `03_revenue_bridge` | Why did revenue move? New, expansion, contraction, lost, unidentified. Ties exactly. |
| `04_unidentified_sales` | What are the sales with no customer ID: wholesale accounts with the ID missing, or a different kind of sale? |
| `05_customer_types_and_frequency` | Do customers order less often or buy less per order? Who are the regular, occasional and one-order customers, how do they move from one year to the next, and which core customers are slowing down? |
| `06_cross_sell` | Which products sell together, what is it worth, and how would a pilot be sized? |
| `07_revenue_contraction_diagnostics` | Why do existing customers spend less: fewer orders, smaller orders, or price and mix? Who are the biggest decliners? |
| `08_growth_plan` | What is each lever worth, in what order, and what is the first 100 days? |
| `09_call_lists` | Whom should an account manager call first, and what is the evidence behind each list? Writes customer-ID lists to `outputs/call_lists/` (not in git). |
| `10_why_customers_buy_less` | Why are customers buying less? Three tests (range, timing, price) that rule explanations out: the decline is not specific to dropped products, not a single event and not pricing. Notebook 10 reads the bridge table from notebook 03. |
| `11_price_volume_mix` | What is the revenue change made of? Volume, price and mix for identified customers, with the split tested on other definitions of a product. Ties exactly to the bridge. |

## Data filters and why

| Issue | Share of rows | Share of net revenue | Handling |
|---|---|---|---|
| Sheet overlap (Dec 2010 in both sheets) | 22,523 rows | n/a | Drop the first sheet's rows on or after the second sheet's start. Otherwise December is double counted. |
| Credit notes | 1.8% | -7.7% | Kept as negatives. Revenue is net of returns. |
| Zero or negative price | 0.6% | -0.8% | Excluded from sales. |
| Non-product codes (postage, fees) | 0.6% | -0.4% | Excluded from product revenue. |
| No Customer ID | 22.5% | 13.6% | Excluded from customer metrics, shown as its own bridge bar, never imputed. Concentrated in December. |
| Repeated lines | 1.1% exact copies | 0.3% | Combined by summing quantity, which keeps credit notes matched. Net revenue unchanged (asserted in code). |
| December 2011 | partial | n/a | Excluded. Both periods are full 12 months (Dec to Nov). |

## Limitations

- **No cost data.** Gross profit uses an assumed 40/50/60% margin (`GROSS_MARGIN` in `src/sales_data.py`). It is not EBITDA.
- **Two years of history.** A year-over-year comparison is one observation, and the data cannot separate a trend from one weak year or season from trend. It limits any model that predicts ahead of time (notebook 05 uses one same-season backtest of about 470 regular customers).
- **The customer types are a convention** (regular = median gap of 45 days or less and 6 or more order days). Head-counts depend on it; the conclusions do not.
- **15% of current revenue has no customer ID**, so retention and customer behaviour describe the identified 85%. The unidentified sales look like a separate retail-priced stream (notebook 04).
- **Call lists are a prioritisation, not a prediction.** Protect and Develop are backtested on one snapshot each; Win back and Sell more cannot be. The data has no names, contact history or cost per call, and only a hold-out pilot shows whether calling works.
- **Observed co-purchase is not causal.** The cross-sell sizing assumes gap customers adopt at 25%, 50% or 100% of the attach rate observed among customers who already buy both. Only a pilot measures the effect.
- **Realization rates and the 25% overlap haircut are judgment calls**, not estimates.
- Revenue at risk uses trailing six-month revenue as a proxy for revenue lost.
- This is a retailer-wholesaler from 2009 to 2011 used as a stand-in for a diligence target, not a real transaction.

## Repo layout

```
src/sales_data.py   shared loader and filters (single source of truth)
notebooks/          01 to 11, each runs on its own
outputs/            tables and images written by the notebooks
docs/               the written guide (PDF and Word)
archive/            earlier notebooks and outputs, kept for reference
tests/              checks on the cleaning rules
run_all.py          runs notebooks 01 to 11 in order
scripts/            noid_monthly_chart.py: monthly no-ID revenue, current year against prior year (run after run_all.py)
```

Author: Michael Nebor. Data: Chen, D. (2012). *Online Retail II*, UCI Machine Learning Repository. https://archive.ics.uci.edu/dataset/502/online+retail+ii


## Notes

- All money is in pounds sterling (£), as in the source data.
- Built with AI assistance; every figure comes from the notebooks and can be regenerated with `python run_all.py`.
