# 📊 Multi-Marketplace Sales Dashboard (Power BI)

**One report for a fashion brand selling on Amazon, Flipkart, Myntra, Ajio and Blinkit. It covers sales, targets, returns and ship-to states, and you can drill from any number down to a single SKU.**

Each marketplace sends its own reports in its own format, so management usually sees five separate pictures. This Power BI report combines them into one star-schema model and answers four questions:

1. **How are we selling?** Net sales, orders, pieces, units per order and average selling price by day, portal, style and zone, with month-on-month change.
2. **Are we hitting targets?** Monthly piece targets per portal and style, tracked by month or by week (W1–W4), with achievement %, the gap and a status icon.
3. **What's coming back, and why?** Return % by month, portal, style and size, plus the return reasons.
4. **Where are orders going?** Net sales and return % by state and zone, on a map of India.

> Built on **synthetic data** for a made-up brand, "DemoWear". The modelling choices come from the reporting I do for real fashion brands.

---

## 🖼️ Report pages

**Overview:** KPI cards, daily sales trend, portal share, style sales, an SKU leaderboard and sales by zone
![Overview](docs/overview.png)

**Targets:** target vs achievement by portal and style, with week-of-month tracking
![Targets](docs/targets.png)

**Returns:** return % by month and portal, a style × size heat-map and return reasons
![Returns](docs/returns.png)

**States:** a bubble map of India, a state leaderboard and return % by zone
![States](docs/states.png)

**SKU Detail (drill-through):** right-click any SKU and choose *Drill through → SKU Detail*
![SKU Detail](docs/sku-detail.png)

### Interactivity

| Feature | How it works |
|---|---|
| **Page buttons** | A page navigator in the header of every page |
| **Slicers** | Month, portal, category, zone, and week of month on Targets |
| **Cross-filtering** | Click any bar, slice or row to filter the rest of the page |
| **Drill-through** | Right-click an SKU anywhere → **SKU Detail**: daily sales, portal split, return reasons and monthly return % for that SKU, with a back button |
| **Report-page tooltip** | Hover over a portal to see its net sales, share, return % and sales by style |
| **Conditional formatting** | Data bars in the leaderboards, a red heat-map for return %, and target status icons |

---

## 🧱 Data model

```
                 dim_date ─────────────┐ (order date, active)
                    │  ┊ (return date, inactive)
                    │  ┊
dim_portal ──► fact_orders        fact_returns ◄── dim_portal
               ▲      ▲                ▲   ▲
     dim_state ┘      │                │   └ dim_state  (ship-to state)
                      │                │
dim_style ──► dim_sku ─────────────────┘
    │
    └──────► fact_targets ◄── dim_portal
```

| Table | Grain | Rows |
|---|---|---|
| `fact_orders` | one order line, with ship-to state | 13,275 |
| `fact_returns` | one return (order date and state looked up in Power Query) | 1,793 |
| `fact_targets` | month × portal × style, in pieces | 120 |
| `dim_date` | one day (DAX calculated table, W1–W4 weeks) | 107 |
| `dim_sku` → `dim_style` | SKU, then style | 48 → 6 |
| `dim_state` | state, zone, map location and lat/long | 18 |
| `dim_portal` | marketplace | 5 |

---

## 💡 Modelling decisions

**Returns are counted on the original order date.** Portal return reports carry only the order ID and the return date. A Power Query merge brings the order date and ship-to state onto each return, so an order placed on 1 Dec and returned on 4 Dec counts against 1 Dec. Return % then compares returns with the sales they came from. A second, **inactive** relationship on the return date, switched on with `USERELATIONSHIP`, gives "returns received per day" from the same table for warehouse planning.

**Targets are pro-rated to any date selection.** Targets are typed per month. The `Target Qty` measure loops over the months in the current selection (`SUMX` + context transition) and takes the share of days selected. A week, half a month or the month-to-date each get a fair target without building a daily target table:

```dax
Target Qty =
SUMX (
    VALUES ( dim_date[Month Start] ),
    VAR MonthStart   = dim_date[Month Start]
    VAR DaysInMonth  = DAY ( EOMONTH ( MonthStart, 0 ) )
    VAR DaysSelected = CALCULATE ( COUNTROWS ( dim_date ) )
    VAR MonthTarget  =
        CALCULATE ( SUM ( fact_targets[target_qty] ), fact_targets[month_start] = MonthStart )
    RETURN MonthTarget * DIVIDE ( DaysSelected, DaysInMonth )
)
```

**Styles sit above SKUs.** Targets are set per style, while sales are per SKU. `dim_style` filters `dim_sku`, which filters the sales, so one style slicer drives both.

**Sizes sort S → M → L → XL, not alphabetically.** A `size_order` column is added in Power Query and used as *Sort by column*. A DAX calculated column for this would create a circular dependency with the column it sorts.

**The map needs no map service.** Power BI's built-in maps send locations to Bing and are often switched off by company security settings. The States page instead puts each state on a scatter chart at its latitude and longitude, with bubble size showing net sales. It renders on any PC, with no geocoding.

**One axis per chart.** Return % by month is a chart of its own, not a second axis on the pieces-sold chart. Dual-axis charts make two unrelated scales look related.

All 28 measures are in [`dax/measures.dax`](dax/measures.dax).

---

## 📈 What the data shows

- **Oct hit 111% of target** because of the Diwali sale week. Sep (92%), Nov (88%) and Dec to date (83%) were all below target.
- **Myntra (21.6%) and Ajio (19.9%) have the highest return rates**, about double Amazon's (10.9%). Blinkit's quick-commerce orders hardly come back (2.1%).
- **"Size too small" is the top return reason** (29% of returned pieces). That points to the size chart, not the product.
- **Three states bring in over a third of net sales:** Maharashtra (14.9%), Karnataka (11.3%) and Delhi (10.5%). South and North zones are about 31% each.
- **Don't over-read state return rates.** Telangana (17.3%) and Tamil Nadu (16.0%) look high, but in this synthetic data the ship-to state is assigned at random, so these gaps are noise from smaller samples. With real data, check order counts before acting on a state-level difference.
- **December's return rate looks low (4.2%)** only because the return window is still open. Returns are dated by order date, so recent months fill in over the next 2–3 weeks. Comparing them with older months too early would mislead.

---

## 🚀 Open it

1. Install **Power BI Desktop** (free, Windows).
2. Open `marketplace-sales-dashboard.pbix`. The data is already loaded, so the report works straight away.
3. To refresh from the CSVs: **Home → Transform data → Edit parameters → DataFolder** → set it to your copy of the `data\` folder (ending with `\`), then **Refresh**.
4. The **semantic model is in [`model/`](model/) as TMDL**: every table, Power Query source, relationship and measure as plain text, saved from Power BI Desktop's project (PBIP) format. Changes show up as readable diffs in Git.
5. To build the core model by hand, follow [`BUILD_GUIDE.md`](BUILD_GUIDE.md). It has checkpoints with the exact numbers each step should show.

## 🗂️ Project structure

```
marketplace-sales-dashboard/
├── marketplace-sales-dashboard.pbix   # the report (data included)
├── model/                              # semantic model as TMDL (tables, relationships, measures)
├── data/                               # synthetic CSVs + make_data.py
├── dax/measures.dax                    # all measures
├── dax/date_table.dax                  # calendar with W1–W4 weeks
├── powerquery/fact_returns.m           # returns ← order date lookup
├── theme/demowear-theme.json           # colour theme
├── docs/                               # page screenshots
└── BUILD_GUIDE.md
```

## 🔒 Data note

All data is **synthetic**, generated by `data/make_data.py`. No real company or customer data is included.

## 👤 Author

**Ashish Kumar**, Senior Data Analyst (e-commerce analytics)
[GitHub](https://github.com/ashishkumar-analytics) · [Email](mailto:ak8538376@gmail.com)
