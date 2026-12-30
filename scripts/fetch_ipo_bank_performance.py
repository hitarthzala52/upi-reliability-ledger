"""
NPCI UPI - IPO Mandate Creation (bank-wise), one CSV per month.
Source: https://www.npci.org.in/product/upi/product-statistics

    uv run python scripts/fetch_ipo_bank_performance.py                 # Jan 2022 -> last month
    uv run python scripts/fetch_ipo_bank_performance.py --headed        # watch it
    uv run python scripts/fetch_ipo_bank_performance.py --start 2024-01 --end 2026-11 --overwrite
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
import time
from datetime import date
from pathlib import Path

from playwright.sync_api import Page, sync_playwright

URL = "https://www.npci.org.in/product/upi/product-statistics"
DEFAULT_OUT = Path(r"C:\Hitarth\Projects\upi-reliability-ledger\data\raw")
TAB = "IPO Mandate Creation"
MONTHS = ["January", "February", "March", "April", "May", "June",
          "July", "August", "September", "October", "November", "December"]
YEAR_LABELS = [str(y) for y in range(2015, date.today().year + 2)]
COLS = ["year", "month", "sr_no", "remitter_bank",
        "total_volume", "approved_pct", "bd_pct", "td_pct"]

# Finds the <ul>/<ol> whose items are the given labels (months or years) and the
# visible label next to it that shows the current choice; tags both.
MARK_JS = r"""
([kind, labels]) => {
  const norm = s => (s || '').replace(/\s+/g, ' ').trim();
  const visible = e => !!(e && e.getClientRects().length);
  document.querySelectorAll(`[data-ipo-${kind}]`).forEach(e => e.removeAttribute(`data-ipo-${kind}`));
  for (const list of document.querySelectorAll('ul, ol, [role=listbox]')) {
    const kids = [...list.children];
    if (kids.length < 2) continue;
    const hits = kids.map(k => norm(k.textContent)).filter(t => labels.includes(t)).length;
    if (hits < Math.min(3, kids.length) || hits < kids.length * 0.8) continue;
    let anc = list.parentElement;
    for (let d = 0; d < 5 && anc; d++, anc = anc.parentElement) {
      const toggle = [...anc.querySelectorAll('*')].find(e =>
        !list.contains(e) && e.children.length === 0 &&
        labels.includes(norm(e.textContent)) && visible(e));
      if (toggle) {
        list.setAttribute(`data-ipo-${kind}`, 'list');
        toggle.setAttribute(`data-ipo-${kind}`, 'toggle');
        return true;
      }
    }
  }
  return false;
}
"""

# Fallback: click the innermost element of the matching list item via JS.
CLICK_ITEM_JS = r"""
([kind, value]) => {
  const norm = s => (s || '').replace(/\s+/g, ' ').trim();
  const list = document.querySelector(`[data-ipo-${kind}="list"]`);
  if (!list) return false;
  for (const item of list.children) {
    if (norm(item.textContent) !== value) continue;
    const leaf = [...item.querySelectorAll('*')].reverse()
      .find(x => x.children.length === 0 && norm(x.textContent) === value) || item;
    leaf.click();
    return true;
  }
  return false;
}
"""


# ------------------------------- parsing ----------------------------------- #
def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s or "").strip()


def to_int(s: str) -> int | None:            # "80,19,177" -> 8019177
    d = re.sub(r"[^\d]", "", s or "")
    return int(d) if d else None


def to_pct(s: str) -> float | None:          # "95.09%" -> 95.09
    try:
        return float(re.sub(r"[^\d.\-]", "", s or ""))
    except ValueError:
        return None


# ------------------------------- page -------------------------------------- #
def open_tab(page: Page) -> None:
    page.goto(URL, wait_until="domcontentloaded", timeout=120_000)
    tab = page.get_by_text(TAB, exact=True).first
    tab.wait_for(state="visible", timeout=60_000)
    tab.click()
    page.locator("table:visible tbody tr").first.wait_for(timeout=60_000)
    time.sleep(2)


def signature(page: Page) -> str:
    try:
        return norm(page.locator("table:visible").first.inner_text(timeout=3_000))[:3000]
    except Exception:
        return ""


def settle(page: Page, before: str, timeout: float = 20) -> None:
    """Wait for the table to change from `before`, then stay stable for 1.5s."""
    end = time.time() + timeout
    while time.time() < end and signature(page) == before:
        time.sleep(0.4)
    last, stable_since = signature(page), time.time()
    while time.time() - stable_since < 1.5 and time.time() < end + 10:
        time.sleep(0.3)
        s = signature(page)
        if s != last:
            last, stable_since = s, time.time()


def mark(page: Page, kind: str, labels: list[str]) -> None:
    if not page.evaluate(MARK_JS, [kind, labels]):
        raise RuntimeError(f"{kind} dropdown not found")


def current(page: Page, kind: str, labels: list[str]) -> str:
    mark(page, kind, labels)
    return norm(page.locator(f'[data-ipo-{kind}="toggle"]').first.inner_text())


def options(page: Page, kind: str, labels: list[str]) -> list[str]:
    mark(page, kind, labels)
    return [norm(t) for t in page.locator(f'[data-ipo-{kind}="list"] > *').all_inner_texts()]


def choose(page: Page, kind: str, labels: list[str], value: str) -> bool:
    """Select `value`; returns True if the selection changed."""
    if current(page, kind, labels) == value:
        return False
    toggle = page.locator(f'[data-ipo-{kind}="toggle"]').first
    item = page.locator(f'[data-ipo-{kind}="list"] > *').filter(
        has_text=re.compile(rf"^\s*{re.escape(value)}\s*$"))
    if item.count() == 0:
        raise RuntimeError(f"'{value}' is not offered in the {kind} dropdown")

    for attempt in ("real-click", "js-click"):
        try:
            toggle.click(timeout=3_000)
            time.sleep(0.5)
            if attempt == "real-click":
                item.first.click(timeout=3_000)
            else:
                page.evaluate(CLICK_ITEM_JS, [kind, value])
        except Exception:
            pass
        end = time.time() + 5
        while time.time() < end:
            time.sleep(0.3)
            try:
                if current(page, kind, labels) == value:
                    return True
            except RuntimeError:
                pass
        page.keyboard.press("Escape")
    raise RuntimeError(f"could not select {kind} '{value}'")


def read_rows(page: Page) -> list[dict]:
    rows = []
    for tr in page.locator("table:visible").first.locator("tbody tr").all():
        c = [norm(x) for x in tr.locator("td").all_inner_texts()]
        if len(c) >= 6 and c[1] and to_int(c[0]) is not None:
            rows.append({"sr_no": to_int(c[0]), "remitter_bank": c[1],
                         "total_volume": to_int(c[2]), "approved_pct": to_pct(c[3]),
                         "bd_pct": to_pct(c[4]), "td_pct": to_pct(c[5])})
    return rows


def fetch_month(page: Page, year: int, month: int) -> list[dict]:
    start_sig = signature(page)
    changed = False
    for kind, labels, value in (("year", YEAR_LABELS, str(year)),
                                ("month", MONTHS, MONTHS[month - 1])):
        before = signature(page)
        if choose(page, kind, labels, value):
            changed = True
            settle(page, before)

    if current(page, "year", YEAR_LABELS) != str(year) or \
       current(page, "month", MONTHS) != MONTHS[month - 1]:
        raise RuntimeError("dropdowns did not keep the selection")
    if changed and signature(page) == start_sig:
        raise RuntimeError("table did not refresh - not saving stale data")
    return read_rows(page)


def write_csv(path: Path, year: int, month: int, rows: list[dict]) -> None:
    tmp = path.with_suffix(".tmp")
    with tmp.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        for r in rows:
            w.writerow({"year": year, "month": month, **r})
    tmp.replace(path)


# ------------------------------- main -------------------------------------- #
def ym(s: str) -> tuple[int, int]:
    y, m = s.split("-")
    return int(y), int(m)


def periods(start: tuple[int, int], end: tuple[int, int]) -> list[tuple[int, int]]:
    (y, m), out = start, []
    while (y, m) <= end:
        out.append((y, m))
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


def main() -> int:
    t = date.today()
    last_month = f"{t.year - 1}-12" if t.month == 1 else f"{t.year}-{t.month - 1:02d}"
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", default="2022-01", help="YYYY-MM (page offers 2022+)")
    ap.add_argument("--end", default=last_month, help="YYYY-MM")
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    ap.add_argument("--overwrite", action="store_true")
    ap.add_argument("--headed", action="store_true")
    ap.add_argument("--retries", type=int, default=2)
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    todo = periods(ym(args.start), ym(args.end))
    ok, empty, failed = [], [], []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=not args.headed,
                                    args=["--disable-blink-features=AutomationControlled"])
        context = browser.new_context(
            viewport={"width": 1400, "height": 1000}, locale="en-IN",
            user_agent=("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                        "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"))
        page = context.new_page()
        try:
            open_tab(page)
            years = set(options(page, "year", YEAR_LABELS))
            print(f"Years offered by NPCI: {sorted(years)}")
            skipped = [(y, m) for y, m in todo if str(y) not in years]
            todo = [(y, m) for y, m in todo if str(y) in years]
            if skipped:
                print(f"Skipping {len(skipped)} months whose year is not offered.")

            last_rows: list[dict] | None = None
            for year, month in todo:
                label = f"{year}-{month:02d}"
                out = args.out / f"ipo_mandate_creation_{year}_{month:02d}.csv"
                if out.exists() and not args.overwrite:
                    print(f"[skip] {label} exists")
                    continue
                for attempt in range(1, args.retries + 2):
                    try:
                        rows = fetch_month(page, year, month)
                        if rows and rows == last_rows:
                            raise RuntimeError("same data as previous month - stale table")
                        if not rows:
                            empty.append(label)
                            print(f"[none] {label}: no rows published")
                        else:
                            write_csv(out, year, month, rows)
                            ok.append(label)
                            print(f"[ok]   {label}: {len(rows)} banks")
                        last_rows = rows or last_rows
                        break
                    except Exception as e:
                        print(f"[retry {attempt}] {label}: {e}")
                        try:
                            page.screenshot(path=str(args.out / f"_debug_{year}_{month:02d}.png"))
                            (args.out / f"_debug_{year}_{month:02d}.html").write_text(
                                page.content(), encoding="utf-8")
                        except Exception:
                            pass
                        if attempt > args.retries:
                            failed.append(f"{label}: {e}")
                        else:
                            try:
                                open_tab(page)
                            except Exception as e2:
                                print(f"  reload failed: {e2}")
        except KeyboardInterrupt:
            print("\n[stop] interrupted")
        finally:
            try:
                browser.close()
            except Exception:
                pass

    print(f"\nSaved {len(ok)} months, {len(empty)} empty, {len(failed)} failed -> {args.out}")
    for f in failed:
        print("  FAIL", f)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())