"""
Generate fake data for the Multi-Marketplace Sales Dashboard.

Everything is made up: the brand "DemoWear", order IDs, SKUs, prices, returns
and targets. The shape follows a real fashion brand selling on several Indian
marketplaces:
  - order lines with a portal, SKU, quantity, selling price and status
  - a returns report that has only the order ID and return date (like real
    portal returns reports), so the order date has to be looked up
  - monthly piece targets per portal and style, typed in by management

Run:  python data/make_data.py
"""
import csv
import math
import os
import random
from datetime import date, timedelta

random.seed(11)
HERE = os.path.dirname(os.path.abspath(__file__))

START, END = date(2026, 9, 1), date(2026, 12, 16)      # data runs to "today"

STYLES = [  # style, name, category, season, pieces/day for the style, MRP
    ("DW-TSH", "Cotton T-Shirt", "Men", "All", 36.0, 499),
    ("DW-POLO", "Polo T-Shirt", "Men", "All", 16.0, 799),
    ("DW-TRK", "Track Pants", "Men", "Winter", 24.0, 899),
    ("DW-HOOD", "Fleece Hoodie", "Men", "Winter", 14.0, 1299),
    ("DW-SHT", "Running Shorts", "Men", "Summer", 18.0, 549),
    ("DW-TNK", "Tank Top", "Women", "Summer", 12.0, 399),
]
COLOURS = {"DW-TSH": ["BLK", "WHT"], "DW-POLO": ["NVY", "OLV"], "DW-TRK": ["BLK", "GRY"],
           "DW-HOOD": ["MRN", "BLK"], "DW-SHT": ["BLK", "BLU"], "DW-TNK": ["PNK", "WHT"]}
SIZES = {"S": 0.15, "M": 0.35, "L": 0.32, "XL": 0.18}

# portal: (share of sales, discount off MRP, return rate, order-ID prefix, model)
PORTALS = {
    "Amazon":   (0.34, 0.35, 0.12, "40", "Marketplace"),
    "Flipkart": (0.24, 0.40, 0.15, "OD", "Marketplace"),
    "Myntra":   (0.22, 0.45, 0.26, "MY", "Fashion"),
    "Ajio":     (0.12, 0.50, 0.22, "FN", "Fashion"),
    "Blinkit":  (0.08, 0.25, 0.03, "BL", "Quick commerce"),
}
RETURN_REASONS = ["Size too small", "Size too large", "Colour different", "Quality not as expected",
                  "Changed mind", "Damaged in transit"]


# ship-to states with a rough share of e-commerce fashion orders, and their zone
STATES = [
    ("Maharashtra", "West", 15), ("Karnataka", "South", 11), ("Delhi", "North", 10), ("Tamil Nadu", "South", 8),
    ("Uttar Pradesh", "North", 8), ("Telangana", "South", 7), ("Gujarat", "West", 6), ("West Bengal", "East", 6),
    ("Haryana", "North", 5), ("Punjab", "North", 4), ("Rajasthan", "North", 4), ("Kerala", "South", 4),
    ("Madhya Pradesh", "Central", 3), ("Bihar", "East", 2), ("Odisha", "East", 2), ("Assam", "East", 2),
    ("Andhra Pradesh", "South", 2), ("Jharkhand", "East", 1),
]


# approximate state centres (lat, lon), used to place states on the bubble map
STATE_CENTRES = {
    "Maharashtra": (19.6, 75.6), "Karnataka": (15.0, 75.7), "Delhi": (28.6, 77.2), "Tamil Nadu": (11.0, 78.4),
    "Uttar Pradesh": (27.0, 80.9), "Telangana": (17.9, 79.0), "Gujarat": (22.6, 71.6), "West Bengal": (23.0, 87.8),
    "Haryana": (29.4, 76.0), "Punjab": (31.0, 75.4), "Rajasthan": (26.6, 73.8), "Kerala": (10.4, 76.3),
    "Madhya Pradesh": (23.5, 78.0), "Bihar": (25.8, 85.6), "Odisha": (20.5, 84.4), "Assam": (26.2, 92.8),
    "Andhra Pradesh": (15.9, 79.7), "Jharkhand": (23.4, 85.3),
}


def ship_state(order_id):
    """Pick a state from the order ID (a hash, so the sales numbers and random draws are unchanged)."""
    import hashlib
    h = int(hashlib.md5(order_id.encode()).hexdigest(), 16) % sum(w for *_, w in STATES)
    for name, _, w in STATES:
        if h < w:
            return name
        h -= w


def poisson(lam):
    if lam <= 0:
        return 0
    L, k, p = math.exp(-lam), 0, 1.0
    while True:
        k += 1
        p *= random.random()
        if p <= L:
            return k - 1


def trend(season, d):
    t = (d - START).days / (END - START).days
    return {"Winter": 0.5 + 1.1 * t, "Summer": 1.3 - 0.8 * t}.get(season, 1.0)


def festive(d):
    # Diwali sale week (late Oct) and a month-end sale bump
    if date(2026, 10, 15) <= d <= date(2026, 10, 22):
        return 1.9
    return 1.15 if d.day >= 26 else 1.0


def write(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(f"{name:20s} {len(rows):>7,} rows")


def main():
    skus = []
    for style, name, cat, season, base, mrp in STYLES:
        for colour in COLOURS[style]:
            cshare = random.uniform(0.4, 0.6)
            for size, sshare in SIZES.items():
                skus.append({"sku": f"{style}-{colour}-{size}", "style": style, "colour": colour, "size": size,
                             "season": season, "mrp": mrp, "rate": base * cshare * sshare * random.uniform(0.7, 1.3)})

    orders, returns = [], []
    line_no, ret_no = 0, 0
    d = START
    while d <= END:
        weekend = 1.15 if d.weekday() >= 5 else 1.0
        for s in skus:
            for portal, (share, disc, rrate, prefix, _) in PORTALS.items():
                pieces = poisson(s["rate"] * share * trend(s["season"], d) * festive(d) * weekend)
                while pieces > 0:
                    qty = 2 if (pieces >= 2 and random.random() < 0.12) else 1
                    pieces -= qty
                    line_no += 1
                    order_id = f"{prefix}-{d.strftime('%y%m%d')}-{line_no:06d}"
                    price = round(s["mrp"] * (1 - disc) * random.uniform(0.92, 1.08))
                    cancelled = random.random() < 0.04
                    status = "Cancelled" if cancelled else "Shipped"
                    orders.append([order_id, d.isoformat(), portal, s["sku"], qty, price,
                                   0 if cancelled else qty * price, status, ship_state(order_id)])
                    # returns: only shipped lines, 5-20 days later, only if that date has happened
                    if not cancelled and random.random() < rrate:
                        rdate = d + timedelta(days=random.randint(5, 20))
                        if rdate <= END:
                            ret_no += 1
                            reason = random.choices(RETURN_REASONS, weights=[30, 18, 12, 15, 20, 5])[0]
                            returns.append([f"RT-{ret_no:06d}", order_id, s["sku"], rdate.isoformat(),
                                            qty, qty * price, reason])
        d += timedelta(days=1)

    # monthly targets: last year's pace + growth, rounded to 10 pieces (typed by management)
    targets = []
    for month in (date(2026, 9, 1), date(2026, 10, 1), date(2026, 11, 1), date(2026, 12, 1)):
        days = (date(month.year + month.month // 12, month.month % 12 + 1, 1) - month).days
        mid = month + timedelta(days=14)
        for style, name, cat, season, base, mrp in STYLES:
            for portal, (share, *_rest) in PORTALS.items():
                expected = base * share * days * {"Winter": 0.5 + 1.1 * ((mid - START).days / (END - START).days),
                                                  "Summer": 1.3 - 0.8 * ((mid - START).days / (END - START).days)
                                                  }.get(season, 1.0)
                target = round(expected * random.uniform(0.95, 1.25) / 10) * 10
                targets.append([month.isoformat(), portal, style, max(target, 10)])

    write("dim_sku.csv", ["sku", "style", "colour", "size", "season", "mrp"],
          [[s[k] for k in ("sku", "style", "colour", "size", "season", "mrp")] for s in skus])
    write("dim_style.csv", ["style", "style_name", "category", "season"],
          [[s, n, c, se] for s, n, c, se, *_ in STYLES])
    write("dim_portal.csv", ["portal", "portal_type"], [[p, v[4]] for p, v in PORTALS.items()])
    write("fact_orders.csv", ["order_id", "order_date", "portal", "sku", "qty", "unit_price", "amount", "status",
                              "ship_state"], orders)
    write("dim_state.csv", ["state", "zone", "map_location", "lat", "lon"],
          [[n, z, f"{n}, India", *STATE_CENTRES[n]] for n, z, _ in STATES])
    write("fact_returns.csv", ["return_id", "order_id", "sku", "return_date", "return_qty", "refund_amount",
                               "reason"], returns)
    write("fact_targets.csv", ["month_start", "portal", "style", "target_qty"], targets)


if __name__ == "__main__":
    main()
