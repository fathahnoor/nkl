"""Check the latest NKL winner recap before and after publishing it."""

import argparse
from collections import Counter
import csv
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
import re
from time import sleep
from urllib.error import URLError
from urllib.parse import urlencode, urljoin
from urllib.request import urlopen
from zipfile import ZipFile


RECAP = Path(__file__).resolve().parent
ROOT = RECAP.parents[1]
WEB = ROOT / "Salin-Kode-Nusuk"


MONTHS = (
    "Januari", "Februari", "Maret", "April", "Mei", "Juni",
    "Juli", "Agustus", "September", "Oktober", "November", "Desember",
)


def format_period(start, end):
    if (start.year, start.month) == (end.year, end.month):
        return f"{start.day}-{end.day} {MONTHS[end.month - 1]} {end.year}"
    start_year = f" {start.year}" if start.year != end.year else ""
    return (f"{start.day} {MONTHS[start.month - 1]}{start_year}-"
            f"{end.day} {MONTHS[end.month - 1]} {end.year}")


def check_country_order(rows):
    with (RECAP / "agregat-grafik.csv").open(encoding="utf-8-sig", newline="") as file:
        chart_rows = list(csv.DictReader(file))

    for prize in ("umrah", "zamzam"):
        dates_by_country = {}
        for row in rows:
            category = "umrah" if "umrah" in row["prize"].lower() else "zamzam"
            if category == prize:
                dates_by_country.setdefault(row["code"], []).append(row["date"])
        expected = sorted(dates_by_country, key=lambda code: (
            -len(dates_by_country[code]),
            -date.fromisoformat(max(dates_by_country[code])).toordinal(), code
        ))
        actual = list(dict.fromkeys(
            row["kode_negara"] for row in chart_rows if row["hadiah"] == prize
        ))
        if actual != expected:
            raise ValueError(
                f"{prize.capitalize()} countries are out of order. "
                f"Expected {', '.join(expected)}, got {', '.join(actual)}"
            )


def check_local():
    datasets = (
        (path, json.loads(path.read_text(encoding="utf-8-sig")))
        for path in sorted(RECAP.glob("kartu-*.json"))
    )
    dataset, rows = max(datasets, key=lambda item: max(row["date"] for row in item[1]))
    dates = [date.fromisoformat(row["date"]) for row in rows]
    period = format_period(min(dates), max(dates))
    counts = Counter(
        "umrah" if "umrah" in row["prize"].lower() else "zamzam" for row in rows
    )
    metadata = json.loads((RECAP / "validasi.json").read_text(encoding="utf-8-sig"))
    if (metadata["source"], metadata["source_sha256"], metadata["totals"]) != (
        dataset.name, sha256(dataset.read_bytes()).hexdigest(), counts
    ):
        raise ValueError("Chart metadata does not match the latest dataset")

    check_country_order(rows)

    chart = dataset.stem.replace("kartu-", "rekap-pemenang-", 1) + "-nkl.png"
    chart_bytes = (WEB / chart).read_bytes()
    if sha256(chart_bytes).hexdigest() != metadata["chart_sha256"]:
        raise ValueError(f"Chart bytes do not match validation metadata: {chart}")

    index = (WEB / "index.html").read_bytes()
    section = re.search(r'<section id="rekap-pemenang"[^>]*>(.*?)</section>',
                        index.decode("utf-8"), re.DOTALL)
    summary = (
        f"Rekap {period}: {counts['umrah']} pemenang Umrah dan "
        f"{counts['zamzam']} pemenang Zamzam ({len(rows)} kartu)."
    )
    versioned_chart = f"{chart}?v={metadata['chart_sha256'][:12]}"
    if not section or summary not in section[1] or not any(
        all(f'{attr}="{url}"' in section[1] for attr in ("src", "href"))
        for url in (chart, versioned_chart)
    ):
        raise ValueError(f"Web recap does not match {dataset.name}")

    with ZipFile(ROOT / "Salin-Kode-Nusuk.zip") as archive:
        files = {path.relative_to(ROOT).as_posix(): path
                 for path in WEB.rglob("*") if path.is_file()}
        members = [info.filename for info in archive.infolist() if not info.is_dir()]
        if sorted(members) != sorted(files):
            raise ValueError("Offline ZIP file list does not match the web folder")
        for name, path in files.items():
            if archive.read(name) != path.read_bytes():
                raise ValueError(f"Offline ZIP contains a different copy of {name}")

    print(f"Local recap and all {len(files)} ZIP files match. {summary}", flush=True)
    return {"index.html": index, chart: chart_bytes}


def check_live(base_url, assets, attempts):
    for attempt in range(1, attempts + 1):
        try:
            for name, expected in assets.items():
                query = urlencode({"nkl_verify": sha256(expected).hexdigest()})
                url = urljoin(base_url.rstrip("/") + "/", name) + "?" + query
                with urlopen(url, timeout=10) as response:
                    if response.status != 200 or response.read() != expected:
                        raise ValueError(f"Published {name} differs from the local version")
        except (URLError, TimeoutError, ValueError) as error:
            if attempt == attempts:
                raise ValueError(f"Public recap verification failed: {error}") from error
            print(f"Attempt {attempt}: {error}. Retrying in 10 seconds.", flush=True)
            sleep(10)
        else:
            print("Public HTML and chart both match the publication files.")
            return


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", help="Base URL of the published site")
    parser.add_argument("--attempts", type=int, choices=range(1, 7), default=1)
    args = parser.parse_args()
    try:
        assets = check_local()
        if args.live:
            check_live(args.live, assets, args.attempts)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
