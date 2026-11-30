"""Read every quarter offered by the House, validating before replacing the snapshot."""

import csv
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timezone
from decimal import Decimal
from html.parser import HTMLParser
import io
import json
from pathlib import Path
import re
from urllib.parse import urljoin, urlsplit
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
SOURCE = "https://www.ourcommons.ca/proactivedisclosure/en/members"
CATEGORIES = ["Salaries", "Travel", "Hospitality", "Contracts"]


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.periods = {}
        self.csv = []
        self.member_rows = 0

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "tr" and "expenses-main-info" in attrs.get("class", "").split():
            self.member_rows += 1
        if tag != "a":
            return
        href = attrs.get("href", "")
        classes = attrs.get("class", "").split()
        if "quarter" in classes:
            match = re.fullmatch(
                r"/proactivedisclosure/en/members/(\d{4})/([1-4])",
                urlsplit(href).path,
            )
            if not match:
                raise ValueError(f"Unrecognized quarter address: {href}")
            # The optional summaryId changes across requests. The published
            # year/quarter permalink returns the same quarter-specific CSV.
            self.periods[tuple(map(int, match.groups()))] = urljoin(SOURCE, match[0])
        if "csv-btn" in classes and href.endswith("/csv"):
            self.csv.append(urljoin(SOURCE, href))


def get(url):
    if urlsplit(url).netloc != "www.ourcommons.ca":
        raise ValueError("Unexpected publisher")
    with urlopen(
        Request(url, headers={"User-Agent": "CoolCode.ca Member Ledger"}), timeout=90
    ) as r:
        return r.read().decode("utf-8-sig")


def normalize(value):
    return " ".join(value.split())


def member_name(value):
    # Titles change between reports. Preserve the House's accents and full given names.
    name = re.sub(
        r"\b(?:Right Hon\.|Rt\. Hon\.|Hon\.)\s*", "", normalize(value), flags=re.I
    )
    parts = name.split(",", 1)
    return normalize(" ".join(reversed(parts)))


def read_csv(text):
    reader = csv.DictReader(io.StringIO(text))
    if reader.fieldnames != ["Name", "Constituency", "Caucus", *CATEGORIES]:
        raise ValueError(f"Unexpected columns: {reader.fieldnames}")
    rows = []
    seen = set()
    for row in reader:
        name, riding, caucus = (
            member_name(row["Name"]),
            normalize(row["Constituency"]),
            normalize(row["Caucus"]),
        )
        key = (name, riding)
        if not all(key) or key in seen:
            raise ValueError(f"Missing or ambiguous member and riding: {key}")
        seen.add(key)
        cents = [Decimal(row[c]) * 100 for c in CATEGORIES]
        if any(d != d.to_integral_value() for d in cents):
            raise ValueError("Expense is not a whole number of cents")
        rows.append([name, riding, caucus, *map(int, cents)])
    if not rows:
        raise ValueError("Empty quarterly report")
    return rows


def period(item):
    (year, quarter), url = item
    page = Links()
    page.feed(get(url))
    if len(page.csv) != 1:
        raise ValueError(f"No unique member summary CSV at {url}")
    rows = read_csv(get(page.csv[0]))
    if page.member_rows != len(rows):
        raise ValueError(f"House page and CSV disagree on the record count at {url}")
    month = (quarter * 3) % 12 + 1
    start = date(year if quarter == 4 else year - 1, month, 1)
    end = date(
        year if quarter == 4 else year - 1, month + 2, 30 if quarter in (1, 2) else 31
    )
    return dict(
        id=f"{year}-q{quarter}",
        label=f"{year-1}–{str(year)[2:]} Q{quarter}",
        start=str(start),
        end=str(end),
        source=url,
        csv=page.csv[0],
        rows=rows,
    )


def save(path, data):
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n")
    temp.replace(path)


def merge_history(previous, live):
    """Retain older quarters if they rotate off the House index."""
    if not live:
        raise ValueError("No quarterly reports")
    if previous and live[-1]["end"] < previous[-1]["end"]:
        raise ValueError("Latest source quarter moved backwards")
    indexed = {r["id"]: r for r in live}
    for r in previous:
        if r["id"] not in indexed:
            if r["start"] >= live[0]["start"]:
                raise ValueError("A quarter is missing within current source coverage")
            indexed[r["id"]] = r
    reports = sorted(indexed.values(), key=lambda r: r["start"])
    for left, right in zip(reports, reports[1:]):
        if (
            date.fromisoformat(right["start"]) - date.fromisoformat(left["end"])
        ).days != 1:
            raise ValueError("Nonconsecutive quarterly reports")
    return reports


def main():
    where = ROOT / "web/data"
    where.mkdir(exist_ok=True)
    page = Links()
    page.feed(get(SOURCE))
    with ThreadPoolExecutor(max_workers=3) as pool:
        reports = list(pool.map(period, sorted(page.periods.items())))
    if not reports:
        raise ValueError("Empty quarter index")
    path = where / "catalogue.json"
    previous = json.loads(path.read_text())["reports"] if path.exists() else []
    reports = merge_history(previous, reports)
    count = sum(len(r["rows"]) for r in reports)
    save(path, {"categories": CATEGORIES, "reports": reports, "source": SOURCE})
    save(
        where / "status.json",
        {
            "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "count": count,
            "quarters": len(reports),
            "latest_period_end": reports[-1]["end"],
        },
    )
    print(
        f"{count:,} member reports across {len(reports)} quarters through {reports[-1]['end']}"
    )


if __name__ == "__main__":
    main()
