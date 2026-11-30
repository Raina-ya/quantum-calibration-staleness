"""Build a broad, explicitly unverified literature discovery library from OpenAlex."""

from __future__ import annotations

import csv
import json
import re
import time
import urllib.parse
import urllib.request
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
QUERY_FILE = ROOT / "literature" / "search_queries.json"
CSV_FILE = ROOT / "literature" / "library.csv"
BIB_FILE = ROOT / "literature" / "references.bib"
TARGET = 160
PER_QUERY = 35


def fetch(query: str) -> list[dict]:
    params = urllib.parse.urlencode(
        {
            "search": query,
            "per-page": PER_QUERY,
            "select": "id,doi,title,publication_year,publication_date,primary_location,authorships,cited_by_count,abstract_inverted_index,type,open_access",
        }
    )
    request = urllib.request.Request(
        f"https://api.openalex.org/works?{params}",
        headers={"User-Agent": "quantum-calibration-staleness/0.1 (literature discovery)"},
    )
    with urllib.request.urlopen(request, timeout=45) as response:
        return json.load(response)["results"]


def abstract_text(index: dict | None) -> str:
    if not index:
        return ""
    ordered: list[tuple[int, str]] = []
    for word, positions in index.items():
        ordered.extend((position, word) for position in positions)
    return " ".join(word for _, word in sorted(ordered))


def normalized_title(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", title.lower()).strip()


def cite_key(work: dict) -> str:
    authors = work.get("authorships") or []
    surname = "anon"
    if authors:
        name = authors[0].get("author", {}).get("display_name", "anon")
        surname = re.sub(r"[^A-Za-z0-9]", "", name.split()[-1]).lower() or "anon"
    word = next((w for w in re.findall(r"[A-Za-z0-9]+", work["title"]) if len(w) > 3), "work")
    return f"{surname}{work.get('publication_year') or 'nd'}{word.lower()}"


def bib_escape(value: str) -> str:
    return value.replace("\\", "").replace("{", "").replace("}", "")


def main() -> None:
    queries = json.loads(QUERY_FILE.read_text(encoding="utf-8"))["queries"]
    works: dict[str, dict] = {}
    families: defaultdict[str, set[str]] = defaultdict(set)

    for item in queries:
        for work in fetch(item["query"]):
            title = (work.get("title") or "").strip()
            if not title:
                continue
            identity = (work.get("doi") or normalized_title(title)).lower()
            works.setdefault(identity, work)
            families[identity].add(item["family"])
        time.sleep(0.12)

    ranked = sorted(
        works.items(),
        key=lambda item: (
            len(families[item[0]]),
            bool(item[1].get("abstract_inverted_index")),
            item[1].get("cited_by_count") or 0,
        ),
        reverse=True,
    )[:TARGET]

    rows = []
    used_keys: defaultdict[str, int] = defaultdict(int)
    bib_entries = []
    for identity, work in ranked:
        base_key = cite_key(work)
        used_keys[base_key] += 1
        key = base_key if used_keys[base_key] == 1 else f"{base_key}{used_keys[base_key]}"
        location = work.get("primary_location") or {}
        source = location.get("source") or {}
        authors = [a.get("author", {}).get("display_name", "") for a in work.get("authorships") or []]
        doi = (work.get("doi") or "").removeprefix("https://doi.org/")
        abstract = abstract_text(work.get("abstract_inverted_index"))
        rows.append(
            {
                "key": key,
                "title": work["title"],
                "authors": "; ".join(filter(None, authors)),
                "year": work.get("publication_year") or "",
                "publication_date": work.get("publication_date") or "",
                "venue": source.get("display_name") or "",
                "doi": doi,
                "openalex_id": work.get("id") or "",
                "landing_page": location.get("landing_page_url") or "",
                "pdf_url": location.get("pdf_url") or "",
                "open_access": (work.get("open_access") or {}).get("oa_status") or "",
                "cited_by_count": work.get("cited_by_count") or 0,
                "search_families": ";".join(sorted(families[identity])),
                "abstract": abstract,
                "screening_decision": "pending",
                "reading_level": "metadata",
                "bibliography_verified": "no",
                "claim_verified": "no",
                "notes": "",
            }
        )
        fields = [
            f"  title = {{{bib_escape(work['title'])}}}",
            f"  author = {{{bib_escape(' and '.join(authors) or 'Unknown')}}}",
            f"  year = {{{work.get('publication_year') or ''}}}",
        ]
        if source.get("display_name"):
            fields.append(f"  journal = {{{bib_escape(source['display_name'])}}}")
        if doi:
            fields.append(f"  doi = {{{doi}}}")
        fields.append(f"  note = {{Discovery record from OpenAlex; bibliographic fields unverified}}")
        bib_entries.append(f"@article{{{key},\n" + ",\n".join(fields) + "\n}")

    with CSV_FILE.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    BIB_FILE.write_text("\n\n".join(bib_entries) + "\n", encoding="utf-8")
    print(f"Wrote {len(rows)} deduplicated candidates")
    print(f"Abstracts available: {sum(bool(row['abstract']) for row in rows)}")


if __name__ == "__main__":
    main()
