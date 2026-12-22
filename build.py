"""Build stock.json for the FarmGate Store page on enigmafarms.ca.

Input: a text file with one line per Cova product: SKU QTY PRETAX_PRICE
(QTY can be 0 or missing products are treated as sold out).
Output: stock.json, keyed by "size|name" exactly as the page's menu rows.
Each item is [stock_level, tax_in_price]; stock_level is 1, 2 or 3 (3 means 3+),
and 0 means sold out (the page hides it).
Prints what changed since the last stock.json.

Usage: python3 build.py cova.txt "December 23, 2026" [--no-prices]
With --no-prices every price is null and the page keeps its own prices.
"""
import json
import sys
from decimal import Decimal, ROUND_HALF_UP

HST = Decimal("1.15")  # New Brunswick HST, prices on the page are tax in


def tax_in(pretax):
    v = Decimal(pretax) * HST
    if abs(v - v.to_integral_value()) <= Decimal("0.007"):
        return int(v.to_integral_value())
    return float(v.quantize(Decimal("0.01"), ROUND_HALF_UP))


def main(src, updated, prices=True):
    menu = json.load(open("menu-map.json"))
    cova = {}
    for line in open(src):
        p = line.split()
        if len(p) >= 2:
            cova[p[0]] = (Decimal(p[1]), p[2] if len(p) > 2 else None)
    try:
        old = json.load(open("stock.json"))["items"]
    except (OSError, ValueError, KeyError):
        old = {}
    items, changes = {}, []
    for key, (sku, _pid) in menu.items():
        qty, pre = cova.get(sku, (Decimal(0), None))
        level = 3 if qty >= 3 else max(int(qty), 0)
        price = tax_in(pre) if pre else (old.get(key) or [0, None])[1]
        if not prices:
            price = None
        items[key] = [level, price]
        if key in old and old[key] != items[key]:
            changes.append(f"{key}: {old[key]} -> {items[key]}")
    missing = [k for k, (s, _) in menu.items() if s not in cova]
    json.dump({"updated": updated, "items": items}, open("stock.json", "w"),
              indent=1, ensure_ascii=False)
    print(f"{len(items)} items, {len(changes)} changed, {len(missing)} not in Cova feed")
    for c in changes:
        print(" ", c)
    for k in missing:
        print("  not in feed (shown as sold out):", k)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], "--no-prices" not in sys.argv)
