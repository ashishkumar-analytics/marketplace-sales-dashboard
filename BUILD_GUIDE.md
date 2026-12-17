# Build Guide: Multi-Marketplace Sales Dashboard in Power BI

> This guide builds the **core model and the first three pages** by hand, which is the best way to learn the DAX. The finished v2 report adds a States page, an SKU drill-through page and a portal tooltip page on top of this. To see those, open the `.pbix` (the model is also in `model/` as TMDL). The extra measures are at the end of [`dax/measures.dax`](dax/measures.dax).

Follow these steps in **Power BI Desktop** (free, Windows). Plan on about 2–3 hours the first time. At each ✅ **Checkpoint**, compare your numbers with the ones given. If they match, your model and DAX are right.

**What you'll end up with:** a 3-page report (Overview, Targets, Returns) built on a star-schema model. It has 20 DAX measures, including pro-rated targets, returns dated by order date, and month-on-month change.

---

## Step 0: Set up

1. Unzip this folder to `C:\PowerBI\marketplace-sales-dashboard\` (or anywhere you like, but then change the path in `powerquery/fact_returns.m`).
2. Open Power BI Desktop → **File → Options and settings → Options → Regional settings** → set *Locale for import* to **English (United States)** so the dates in the CSVs (`2026-09-01`) load correctly.
3. **View → Themes → Browse for themes** → pick `theme/demowear-theme.json`.

---

## Step 1: Load the data (Power Query)

1. **Home → Get data → Text/CSV** → load these six files one by one from `data/`. Click **Transform Data** (not Load) for the first one, then add the rest with **New Source → Text/CSV** inside Power Query:
   - `dim_sku.csv`, `dim_style.csv`, `dim_portal.csv`
   - `fact_orders.csv`, `fact_returns.csv`, `fact_targets.csv`
2. Check the column types (the icon left of each header):
   - Dates → **Date**: `order_date`, `return_date`, `month_start`
   - Whole numbers: `qty`, `return_qty`, `target_qty`, `mrp`
   - Decimal or fixed decimal: `unit_price`, `amount`, `refund_amount`
   - Everything else → Text
3. **Look up the order date for returns.** The returns report only has the order ID. Select `fact_returns` → **Home → Merge Queries**:
   - top table: `fact_returns`, column `order_id`
   - bottom table: `fact_orders`, column `order_id`
   - Join kind: **Left Outer** → OK
   - Click the expand icon on the new `fact_orders` column → tick only **order_date** and **portal** → untick *Use original column name as prefix* → OK.
   - (Or paste `powerquery/fact_returns.m` into **Advanced Editor**. It does the same thing.)
4. **Close & Apply.**

✅ **Checkpoint 1:** in Table view, `fact_orders` has **13,275** rows and `fact_returns` has **1,793** rows, with no blank `order_date`.

---

## Step 2: Date table

1. **Modeling → New table** → paste the code from `dax/date_table.dax`.
2. With `dim_date` selected: **Table tools → Mark as date table** → column `Date`.
3. Click the `Month` column → **Column tools → Sort by column → Month No** (otherwise months sort alphabetically: Dec, Nov, Oct, Sep).

✅ **Checkpoint 2:** `dim_date` has **107** rows (1 Sep to 16 Dec 2026).

---

## Step 3: Relationships (Model view)

Drag columns to create these. All are **many-to-one (*:1), single direction**:

| From (many) | To (one) | Active? |
|---|---|---|
| `fact_orders[order_date]` | `dim_date[Date]` | ✅ |
| `fact_orders[sku]` | `dim_sku[sku]` | ✅ |
| `fact_orders[portal]` | `dim_portal[portal]` | ✅ |
| `dim_sku[style]` | `dim_style[style]` | ✅ |
| `fact_returns[order_date]` | `dim_date[Date]` | ✅ (returns count on the order date) |
| `fact_returns[return_date]` | `dim_date[Date]` | ❌ **inactive** (dotted line; used by *Returns Received*) |
| `fact_returns[sku]` | `dim_sku[sku]` | ✅ |
| `fact_returns[portal]` | `dim_portal[portal]` | ✅ |
| `fact_targets[portal]` | `dim_portal[portal]` | ✅ |
| `fact_targets[style]` | `dim_style[style]` | ✅ |

`fact_targets` has **no** date relationship on purpose. The *Target Qty* measure handles dates itself.

Power BI may auto-create some of these. Check that `fact_returns[return_date]` is the **inactive** one, and delete any relationship not in the table.

**Hide** the key columns in the fact tables (right-click → Hide in report view) so report builders use the dimension columns: all `sku`, `portal`, `style`, `order_date`, `return_date`, `month_start` columns in `fact_*` tables.

---

## Step 4: Measures

1. **Home → Enter data** → name the table `_Measures` → Load. (You can delete its empty column later.)
2. Select `_Measures` → **New measure** → paste each measure from `dax/measures.dax`, one at a time.
3. Formats (Measure tools):
   - ₹ with 0 decimals: Gross Sales, Return Value, Net Sales, Net Sales MTD, Net Sales Prev Month, Avg Selling Price
   - Whole number with thousands separator: Sold Qty, Orders, Cancelled Qty, Returned Qty, Net Qty, Returns Received, Target Gap
   - Whole number: Target Qty (0 decimals)
   - Percentage, 1 decimal: Cancel %, Return %, Achievement %, Net Sales MoM %

✅ **Checkpoint 3:** put these in a Card or Table visual **with no filters**:

| Measure | Expected |
|---|---|
| Gross Sales | ₹57,77,372 (shown as 5,777,372 with US number format) |
| Sold Qty | 13,243 |
| Orders | 12,775 |
| Cancelled Qty | 526 |
| Returned Qty | 1,857 |
| Return Value | ₹7,65,019 (765,019) |
| Net Sales | ₹50,12,353 (5,012,353) |
| Return % | 14.0% |
| Avg Selling Price | ₹436 |
| Unmatched Returns | blank (= 0) |

---

## Step 5: Page 1, "Overview"

Canvas: **View → Page view → Fit to page**; Format page → Canvas settings → 16:9 (1280 × 720).

```
┌──────────────────────────────────────────────────────────────────────┐
│ DemoWear · Marketplace Sales          [Month ▾] [Portal ▾] [Category ▾]│  ← title text box + 3 slicers (dropdown)
├──────────┬──────────┬──────────┬──────────┬──────────────────────────┤
│Net Sales │ Sold Qty │  Orders  │ Return % │ Avg Selling Price         │  ← 5 cards (new Card visual)
│ MoM %    │          │          │          │                           │
├──────────┴──────────┴──────────┴──────────┴──────────────────────────┤
│ Net Sales by day (line chart, X = dim_date[Date])                      │
├───────────────────────────────────┬──────────────────────────────────┤
│ Net Sales by portal (bar chart)   │ Sold Qty by style (bar chart)    │
│ Y = dim_portal[portal]            │ Y = dim_style[style_name]        │
└───────────────────────────────────┴──────────────────────────────────┘
```

- Slicers: `dim_date[Month]`, `dim_portal[portal]`, `dim_style[category]`. Style: Dropdown, multi-select on.
- Net Sales card: add **Net Sales MoM %** as the reference label (new card visual → Reference labels).
- Line chart: X `dim_date[Date]` (turn off date hierarchy: click the dropdown on the field → *Date*), Y `Net Sales`. Add a **Trend line** (Analytics pane).
- Bars: sort descending by value; turn **Data labels** on; turn the X axis off (labels carry the values).
- Give each portal the same colour on every page: Format → Bars → colours → set Amazon blue, Flipkart orange, Myntra aqua, Ajio yellow, Blinkit pink (the theme's first five colours).

✅ **Checkpoint 4:** select **Nov 2026** in the Month slicer → Net Sales **₹13,92,315** (1,392,315), Sold Qty **3,577**, Return % **15.7%**.

---

## Step 6: Page 2, "Targets"

```
┌──────────────────────────────────────────────────────────────────────┐
│ Target vs Achievement                       [Month ▾] [Week W1–W4 ▾] │
├──────────┬──────────┬──────────┬─────────────────────────────────────┤
│Target Qty│ Sold Qty │Achieve % │ Achievement % by portal (bar)       │
│          │          │          │ + constant line at 100%             │
├──────────┴──────────┴──────────┴─────────────────────────────────────┤
│ Matrix: rows = portal ▸ style_name                                    │
│ values = Target Qty | Sold Qty | Target Gap | Achievement % | Status  │
└──────────────────────────────────────────────────────────────────────┘
```

- Slicers: `dim_date[Month]` (single select) and `dim_date[Week of Month]`.
- Matrix: rows `dim_portal[portal]`, then `dim_style[style_name]` (expand with the ⤓ icon). Values in the order shown.
- **Conditional formatting** on Achievement % (Format → Cell elements → Background color → Rules):
  - ≥ 1 → green `#0aac23`
  - ≥ 0.9 and < 1 → yellow `#fbb315`
  - < 0.9 → red `#dc3c3d`
  - Also show the **Target Status** text so the meaning never depends on colour alone.
- Bar chart: Achievement % by portal → Analytics → **Constant line** at 1 (100%), labelled "Target".
- **Important:** targets are set per style, not per size or colour. Don't put `dim_sku` size or colour slicers on this page, because the target won't follow them.

✅ **Checkpoint 5:**

| Selection | Target Qty | Sold Qty | Achievement % |
|---|---|---|---|
| Month = Sep 2026 | 3,620 | 3,350 | 92.5% |
| Month = Oct 2026 (Diwali sale) | 3,990 | 4,442 | 111.3% |
| Month = Nov 2026 | 4,060 | 3,577 | 88.1% |
| Month = Nov 2026, Week = W2 | 947 | 818 | 86.3% |
| Month = Dec 2026 (to 16 Dec, target pro-rated) | 2,250 | 1,874 | 83.3% |

Nov 2026 by portal: Amazon 90.2%, Flipkart 89.7%, Myntra 83.6%, Ajio 84.4%, Blinkit 93.1%.

---

## Step 7: Page 3, "Returns"

```
┌──────────────────────────────────────────────────────────────────────┐
│ Returns                                     [Month ▾] [Portal ▾]      │
├──────────────┬──────────────┬──────────────┬─────────────────────────┤
│ Returned Qty │  Return %    │ Return Value │ Note: recent orders     │
│              │              │              │ can still be returned   │
├──────────────┴──────────────┴──────────────┴─────────────────────────┤
│ Return % by portal (bar)        │ Returned Qty by reason (bar)        │
├─────────────────────────────────┼─────────────────────────────────────┤
│ Top 10 SKUs by Returned Qty     │ Returns Received by day (column)    │
│ (table: sku, Sold, Returned,    │ X = dim_date[Date]                  │
│  Return %)                      │                                     │
└─────────────────────────────────┴─────────────────────────────────────┘
```

- Reason bar: Y `fact_returns[reason]`, X `Returned Qty`, sorted descending.
- Top 10 table: `dim_sku[sku]`, Sold Qty, Returned Qty, Return % → Filters pane → sku → **Top N = 10 by Returned Qty**.
- Add a text box: *"Returns are counted on the order date. Orders from the last ~3 weeks can still be returned, so their Return % will rise."*

✅ **Checkpoint 6:**
- No filters → Return % by portal: Myntra 21.6%, Ajio 19.9%, Flipkart 12.7%, Amazon 10.9%, Blinkit 2.1%
- Top reason: **Size too small** (533 pcs)
- Month = Nov 2026 → Returned Qty **562**, but **Returns Received** in Nov = **630** (different dating, both correct)
- Month = Dec 2026 → Return % only **4.2%**, because the return window is still open

---

## Step 8: Finish and publish

1. Add page names and a small footer on each page: *"Synthetic data · DemoWear"*.
2. **File → Save as** → `marketplace-sales-dashboard.pbix` in the project folder.
3. Take a screenshot of each page (Windows: `Win + Shift + S`), save them as `docs/overview.png`, `docs/targets.png` and `docs/returns.png`.
4. Tell Claude **"dashboard ready"** and share the 3 screenshots. The README already has spots for them, and Claude can publish the repo with the `.pbix` and screenshots.

---

## Things to say in an interview

- **Star schema:** facts (orders, returns, targets) joined to dimensions (date, SKU, style, portal). Styles sit above SKUs, so targets set per style still filter sales.
- **Returns dated by order date:** a merge in Power Query brings the order date onto each return. An inactive relationship plus `USERELATIONSHIP` gives the "returns received" view from the same table.
- **Pro-rated targets:** `SUMX` over months with context transition. Any date selection (a week, part of a month) gets a fair target without a daily target table.
- **The open return window:** recent months always look better on returns. Not knowing this is a classic way to misread e-commerce data.
