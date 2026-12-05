"""Search public Kaggle and Hugging Face dataset listings and record pagination outcomes."""

import argparse
import csv
import json
import re
from pathlib import Path
from time import sleep
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen


TERMS = (
    "fundus", "retinal", "retina", "ophthalmology", "ocular", "macular", "cornea",
    "keratoconus", "glaucoma", "retinopathy", "slit lamp", "cataract", "OCTA",
    "optic disc", "meibography", "gonioscopy", "iris recognition", "periocular",
    "eye gaze", "eye images", "eye ultrasound", "orbital MRI", "ocular surgery",
    "optical coherence tomography", "retinal OCT", "meibomian", "sclera",
    "conjunctiva", "diabetic retinopathy", "eye disease", "retinografia",
    "ophthalmic", "眼底", "眼科",
)


def get_page(url):
    for attempt in range(3):
        try:
            request = Request(url, headers={"User-Agent": "OpenEyeImagingCatalog/1.0"})
            with urlopen(request, timeout=35) as response:
                return json.load(response), response.headers.get("Link", "")
        except (HTTPError, URLError, TimeoutError, ValueError) as error:
            if isinstance(error, HTTPError) and error.code not in {404, 429, 500, 502, 503, 504}:
                raise
            if attempt == 2:
                raise
            sleep(2 ** attempt)


def search(platform, term, hits, first_page=1):
    base = "https://api.kaggle.com/v1/datasets/list?"
    if platform == "huggingface":
        url = "https://huggingface.co/api/datasets?" + urlencode({"search": term, "limit": 500})
    else:
        url = base + urlencode({"search": term, "page": first_page})
    visited = set()
    found = {key for (_, key), (_, _, terms) in hits.items() if term in terms}
    pages = first_page - 1
    try:
        while url:
            if url in visited:
                return pages, len(found), "repeated_pagination_link"
            visited.add(url)
            items, links = get_page(url)
            if not isinstance(items, list):
                raise ValueError("Unexpected dataset list response")
            page_ids = set()
            for item in items:
                if platform == "huggingface":
                    key = item["id"]
                    landing = "https://huggingface.co/datasets/" + key
                    title = key
                else:
                    key = item["ref"]
                    landing = "https://www.kaggle.com/datasets/" + key
                    title = item.get("title") or key
                hits.setdefault((platform, key), (landing, title, set()))[2].add(term)
                page_ids.add(key)
            pages += 1
            if items and page_ids.issubset(found):
                return pages, len(found), "repeated_page"
            found.update(page_ids)
            if platform == "huggingface":
                match = re.search(r'<([^>]+)>;\s*rel="next"', links)
                url = match.group(1) if match else ""
                if url and urlsplit(url).hostname != "huggingface.co":
                    raise ValueError("Unexpected pagination host")
            else:
                url = base + urlencode({"search": term, "page": pages + 1}) if items else ""
                if url:
                    sleep(0.3)
    except (OSError, ValueError, KeyError) as error:
        return pages, len(found), f"incomplete: {error}"
    return pages, len(found), "end_of_results"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("platform", choices=["kaggle", "huggingface"])
    parser.add_argument("output_dir", type=Path)
    parser.add_argument("--resume", action="store_true", help="continue the saved search in this output directory")
    args = parser.parse_args()
    args.output_dir.mkdir(exist_ok=True, parents=True)
    hits = {}
    previous = {}
    if args.resume:
        prefix = args.output_dir / f"{args.platform}_candidates.csv"
        with prefix.open(encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle):
                hits[args.platform, row["id"]] = (row["provider_url"], row["title"], set(row["matched_terms"].split("|")))
        with (args.output_dir / f"{args.platform}_queries.csv").open(encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle):
                previous[row["query"]] = (int(row["pages_read"]), int(row["distinct_results"]), row["outcome"])
    log = []
    for term in TERMS:
        outcome = previous.get(term, (0, 0, ""))
        if outcome[-1] != "end_of_results":
            if args.platform == "huggingface":
                for _, _, terms in hits.values():
                    terms.discard(term)
            first_page = outcome[0] + 1 if args.platform == "kaggle" else 1
            outcome = search(args.platform, term, hits, first_page)
        log.append((term, *outcome))
    hits = {key: value for key, value in hits.items() if value[2]}
    for suffix, header, rows in (
        ("candidates", ("platform", "id", "provider_url", "title", "matched_terms"),
         ((*key, link, title, "|".join(sorted(terms))) for key, (link, title, terms) in sorted(hits.items()))),
        ("queries", ("query", "pages_read", "distinct_results", "outcome"), log),
    ):
        with (args.output_dir / f"{args.platform}_{suffix}.csv").open("w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle, lineterminator="\n")
            writer.writerow(header)
            writer.writerows(rows)
    print(f"{len(hits)} distinct {args.platform} listings across {len(log)} queries")
    if any(outcome[-1] != "end_of_results" for outcome in log):
        parser.exit(1, "Some queries were incomplete. See the query log.\n")


if __name__ == "__main__":
    main()
