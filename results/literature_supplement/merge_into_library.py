"""Merge the 2026-12-02 literature supplement into literature/library.csv (+ references.bib note).

Default is a dry run that changes nothing. `--apply` is refused until the forward-window F3
summary exists, because literature/ is tracked on the frozen commit and must not change before
the forward analyses are done. Needs network access to api.openalex.org on --apply.

  python results/literature_supplement/merge_into_library.py           # dry run
  python results/literature_supplement/merge_into_library.py --apply   # after forward analyses
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
LIB = ROOT / "literature" / "library.csv"
GUARD = ROOT / "data" / "summaries" / "f3_tables_forward_blind.json"
UA = {"User-Agent": "quantum-calibration-staleness/literature-merge (mailto:none)"}
DECISION = {"include_core": "include", "background": "background", "exclude": "exclude"}

# Sources already read or bibliography-verified in this project but absent from library.csv.
# (lookup, screening_decision, reading_level, bibliography_verified, evidence)
READ_BUT_ABSENT = [
    ("doi:10.1088/2058-9565/aeb8eb", "include", "full text", "yes", "verified_references.bib:vishwakarma2026transfer; reading_notes/vishwakarma2026.md"),
    ("doi:10.1145/3600160.3600192", "include", "relevant sections", "yes", "verified_references.bib:xu2023dependability; reading_notes/xu2023.md"),
    ("doi:10.48550/arXiv.2508.21231", "include", "relevant sections", "yes", "verified_references.bib:deng2025health; reading_notes/deng2025.md (same work as candidate W4416875302)"),
    ("doi:10.48550/arXiv.2203.13121", "include", "full_text_skim", "yes", "verified_references.bib:ravi2022cloud; collision_check row 7"),
    ("doi:10.48550/arXiv.2105.09472", "include", "full_text_skim", "yes", "verified_references.bib:dasgupta2021stability; source_verification s.1"),
    ("doi:10.48550/arXiv.2504.04285", "background", "full text", "yes", "verified_references.bib:das2025misreporting; reading_notes/das2025_misreporting.md"),
    ("doi:10.48550/arXiv.2405.18259", "background", "relevant sections", "yes", "verified_references.bib:sankaran2024ranking; reading_notes/sankaran2024_ranking_ties.md"),
    ("doi:10.48550/arXiv.2507.06941", "background", "relevant sections", "yes", "verified_references.bib:ramoa2025calibration; reading_notes/ramoa2025_robust_calibration.md"),
    ("doi:10.48550/arXiv.2601.16123", "background", "relevant sections", "yes", "verified_references.bib:stein2026film; reading_notes/stein2026_film_decoder.md"),
    ("doi:10.1093/qje/qjad043", "background", "abstract", "yes", "verified_references.bib:andrews2024winners"),
    ("doi:10.22331/q-2024-11-27-1542", "background", "relevant sections", "no", "reading_notes/robertson2024.md"),
    ("doi:10.48550/arXiv.2609.27704", "background", "relevant sections", "no", "reading_notes/larrucea2026.md"),
    ("title:Ensemble of Diverse Mappings: Improving Reliability of Quantum Computers by Orchestrating Dissimilar Mistakes", "background", "relevant sections", "no", "reading_notes/tannu2019_ensemble.md; DOI to confirm from OpenAlex match"),
    ("doi:10.1109/ICCAD66269.2025.11240918", "background", "full_text_skim", "yes", "source_verification s.2 (Huo et al., ICCAD 2025)"),
    ("openalex:W3031510546", "include", "full_text_skim", "no", "collision_check row 2 (Wilson et al., QCE 2020; candidate W3031510546)"),
    ("doi:10.48550/arXiv.2211.07880", "background", "full_text_skim", "no", "collision_check round 3 (Smith et al. 2022)"),
    ("doi:10.48550/arXiv.2404.19082", "background", "full_text_skim", "no", "collision_check row 11 and round 3 (Dasgupta dissertation)"),
    ("openalex:W7221043729", "background", "full_text_skim", "no", "collision_check row 4 (candidate W7221043729)"),
]
# Non-literature sources stay only in verified_references.bib: phanerozoic2026drift (dataset), ibm2026calibrationguide (docs).


def get(url: str) -> dict:
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return json.loads(r.read())


def openalex(lookup: str) -> dict | None:
    kind, value = lookup.split(":", 1)
    if kind == "doi":
        try:
            return get("https://api.openalex.org/works/doi:" + urllib.parse.quote(value.lower()))
        except Exception:
            return None
    if kind == "openalex":
        return get("https://api.openalex.org/works/" + value)
    res = get("https://api.openalex.org/works?per-page=1&search=" + urllib.parse.quote(value))["results"]
    return res[0] if res else None


def abstract(inv: dict | None) -> str:
    if not inv:
        return ""
    pos = sorted((i, w) for w, idx in inv.items() for i in idx)
    return " ".join(w for _, w in pos)


def row_from(work: dict, decision: str, level: str, verified: str, families: str, reason: str, note: str) -> dict:
    authors = "; ".join(a["author"]["display_name"] for a in work.get("authorships", []))
    first = (work.get("authorships") or [{"author": {"display_name": "anon"}}])[0]["author"]["display_name"].split()[-1]
    word = next((w for w in re.findall(r"[A-Za-z]+", work.get("title") or "") if len(w) > 3), "work")
    loc = work.get("primary_location") or {}
    return {
        "key": re.sub(r"[^a-z0-9]", "", f"{first}{work.get('publication_year')}{word}".lower()),
        "title": work.get("title") or "", "authors": authors, "year": work.get("publication_year") or "",
        "publication_date": work.get("publication_date") or "",
        "venue": ((loc.get("source") or {}).get("display_name")) or "", "doi": work.get("doi") or "",
        "openalex_id": work.get("id") or "", "landing_page": loc.get("landing_page_url") or "",
        "pdf_url": loc.get("pdf_url") or "", "open_access": (work.get("open_access") or {}).get("is_oa", ""),
        "cited_by_count": work.get("cited_by_count", ""), "search_families": families,
        "abstract": abstract(work.get("abstract_inverted_index")), "screening_decision": decision,
        "reading_level": level, "bibliography_verified": verified, "claim_verified": "no",
        "notes": note, "screening_reason": reason,
    }


def plan() -> dict:
    lib = list(csv.DictReader(open(LIB, encoding="utf-8")))
    cand = [r for r in csv.DictReader(open(HERE / "candidates_2026-12-02.csv", encoding="utf-8"))
            if r["already_in_library"] == "no" and r["openalex_id"] != "W7168901567"]  # SIMSHADOW duplicate
    sync = list(csv.DictReader(open(HERE / "library_field_sync_proposal.csv", encoding="utf-8")))
    covered = {"W4416875302", "W3031510546", "W7221043729"}  # added through READ_BUT_ABSENT instead
    return {"library_rows": len(lib), "field_updates": sync, "read_but_absent": READ_BUT_ABSENT,
            "new_candidates": [c for c in cand if c["openalex_id"] not in covered]}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    p = plan()
    print(f"library.csv now: {p['library_rows']} rows")
    print(f"field updates: {len(p['field_updates'])}")
    print(f"read/verified but absent: {len(p['read_but_absent'])}")
    from collections import Counter
    print(f"new OpenAlex candidates: {len(p['new_candidates'])} {dict(Counter(c['screen_decision_f3'] for c in p['new_candidates']))}")
    print(f"library.csv after merge: {p['library_rows'] + len(p['read_but_absent']) + len(p['new_candidates'])} rows (before DOI dedupe)")
    if not a.apply:
        print("dry run: nothing written")
        return 0
    if not GUARD.exists():
        print("REFUSED: forward-window analyses not found; literature/ stays frozen until then", file=sys.stderr)
        return 5
    lib = list(csv.DictReader(open(LIB, encoding="utf-8")))
    fields = list(lib[0])
    by_key = {r["key"]: r for r in lib}
    for u in p["field_updates"]:
        r = by_key[u["key"]]
        r["reading_level"], r["bibliography_verified"] = u["proposed_reading_level"], u["proposed_bibliography_verified"]
        r["notes"] = (r["notes"] + " | " if r["notes"] else "") + "2026 sync: " + u["evidence"]
    dois = {r["doi"].lower() for r in lib if r["doi"]}
    added = []
    for lookup, dec, lvl, ver, ev in p["read_but_absent"]:
        w = openalex(lookup)
        if w is None:
            print(f"WARNING: no OpenAlex match for {lookup}; add by hand", file=sys.stderr)
            continue
        if (w.get("doi") or "").lower() in dois:
            continue
        added.append(row_from(w, dec, lvl, ver, "supplement_2026-12-02:read_or_verified", "already read or verified in this project", ev))
        dois.add((w.get("doi") or "").lower())
    for c in p["new_candidates"]:
        w = openalex("openalex:" + c["openalex_id"])
        if (w.get("doi") or "").lower() in dois:
            continue
        added.append(row_from(w, DECISION[c["screen_decision_f3"]], c["reading_level"], "no",
                              "supplement_2026-12-02:" + c["route_b_family"], c["screen_reason"],
                              f"q1={c['q1_quantifies_per_property_gap']}; q2={c['q2_defines_calibration_age']}; q3={c['q3_f3_comparator']}"))
        dois.add((w.get("doi") or "").lower())
    keys = set(by_key)
    for r in added:
        base, n = r["key"], 1
        while r["key"] in keys:
            n += 1
            r["key"] = f"{base}{chr(96 + n)}"
        keys.add(r["key"])
    with open(LIB, "w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=fields)
        wr.writeheader()
        wr.writerows(lib + added)
    print(f"wrote {LIB.relative_to(ROOT)}: {len(lib) + len(added)} rows ({len(added)} added)")
    print("next: regenerate references.bib with scripts/build_literature_library.py's bib step, or add entries by hand; record in decision_log")
    return 0


if __name__ == "__main__":
    sys.exit(main())
