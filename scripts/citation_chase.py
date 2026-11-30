"""Create a compact backward/forward citation-chase queue from close seeds."""

from __future__ import annotations

import csv
import json
import urllib.parse
import urllib.request
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SEEDS = ROOT / "literature" / "citation_chase_seeds.json"
OUTPUT = ROOT / "literature" / "citation_chase.csv"
SELECT = "id,doi,title,publication_year,cited_by_count,primary_location"


def get_json(url: str) -> dict:
    request = urllib.request.Request(url, headers={"User-Agent": "quantum-calibration-staleness/0.1"})
    with urllib.request.urlopen(request, timeout=45) as response:
        return json.load(response)


def search_seed(title: str) -> dict:
    query = urllib.parse.urlencode({"search": title, "per-page": 5})
    results = get_json(f"https://api.openalex.org/works?{query}")["results"]
    title_words = set(title.lower().split())
    return max(results, key=lambda work: len(title_words & set((work.get("title") or "").lower().split())))


def select_work(openalex_id: str) -> dict:
    return get_json(f"https://api.openalex.org/works/{openalex_id.rsplit('/', 1)[-1]}?select={SELECT}")


def main() -> None:
    rows: dict[tuple[str, str], dict] = {}
    for title in json.loads(SEEDS.read_text(encoding="utf-8"))["seeds"]:
        seed = search_seed(title)
        seed_id = seed["id"]
        seed_title = seed["title"]
        for reference_id in (seed.get("referenced_works") or [])[:30]:
            try:
                work = select_work(reference_id)
            except Exception:
                continue
            rows[(seed_id, work["id"])] = {"direction": "backward", "seed": seed_title, "work": work}
        filter_value = urllib.parse.quote(seed_id)
        url = f"https://api.openalex.org/works?filter=cites:{filter_value}&per-page=30&select={SELECT}"
        try:
            citations = get_json(url)["results"]
        except Exception:
            citations = []
        for work in citations:
            rows[(seed_id, work["id"])] = {"direction": "forward", "seed": seed_title, "work": work}

    output_rows = []
    for item in rows.values():
        work = item["work"]
        location = work.get("primary_location") or {}
        output_rows.append(
            {
                "seed": item["seed"],
                "direction": item["direction"],
                "title": work.get("title") or "",
                "year": work.get("publication_year") or "",
                "doi": (work.get("doi") or "").removeprefix("https://doi.org/"),
                "openalex_id": work.get("id") or "",
                "landing_page": location.get("landing_page_url") or "",
                "cited_by_count": work.get("cited_by_count") or 0,
                "screening_decision": "pending",
                "reason": "",
            }
        )
    output_rows.sort(key=lambda row: (row["seed"], row["direction"], -int(row["cited_by_count"])))
    with OUTPUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=output_rows[0].keys())
        writer.writeheader()
        writer.writerows(output_rows)
    print(f"Wrote {len(output_rows)} seed-direction citation links")


if __name__ == "__main__":
    main()
