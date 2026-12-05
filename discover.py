"""Export candidate dataset DOIs from DataCite for review against the catalog."""

import argparse
import csv
import json
import sys
from datetime import date
from pathlib import Path
from tempfile import NamedTemporaryFile
from time import sleep
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen

from catalog import ROOT, read_csv

# Scope this high-recall search to dataset titles. Some hits contain measurements
# only. The candidate export preserves those hits for screening.
TITLE_QUERY = (
    'retina OR retinal OR fundus OR macular OR choroidal OR foveal OR cornea OR '
    'corneal OR keratoconus OR conjunctival OR ophthalmic OR ophthalmology OR '
    'ocular OR periocular OR cataract OR glaucoma OR retinopathy OR blepharitis OR '
    'meibography OR gonioscopy OR keratitis OR trachoma OR retinoblastoma OR '
    '"slit lamp" OR "adaptive optics scanning light ophthalmoscopy" OR '
    '"iris image" OR "iris images" OR "iris recognition" OR "iris segmentation" OR '
    '"eye image" OR "eye images" OR "eye imaging" OR "eye video" OR "eye tracking images" OR '
    '"near eye" OR "optic disc" OR "optic nerve head" OR "orbital CT" OR "orbital MRI" OR '
    'retinografía OR rétine OR cornée OR 眼底 OR 眼科'
)
FIELDS = ("doi", "title", "provider_url", "publisher", "year", "exact_catalog_doi")


def fetch(url):
    for attempt in range(5):
        try:
            request = Request(url, headers={"User-Agent": "OpenEyeImagingCatalog/1.0"})
            with urlopen(request, timeout=90) as response:
                return json.load(response)
        except (HTTPError, URLError, TimeoutError) as error:
            if isinstance(error, HTTPError) and error.code not in {429, 500, 502, 503, 504}:
                raise
            if attempt == 4:
                raise
            sleep(2 ** attempt)


def discover(cutoff, catalog):
    params = {
        "query": f"titles.title:({TITLE_QUERY}) AND registered:[* TO {cutoff}T23:59:59Z]",
        "resource-type-id": "dataset",
        "fields[dois]": "titles,url,publisher,publicationYear",
        "page[size]": 500,
        "page[cursor]": "1",
    }
    url = "https://api.datacite.org/dois?" + urlencode(params)
    by_doi = {row["dataset_doi"].lower(): row["id"] for row in catalog if row["dataset_doi"]}
    hits = {}
    pages = set()
    while url:
        if url in pages or urlsplit(url).hostname != "api.datacite.org":
            raise ValueError("Unexpected pagination link from DataCite")
        pages.add(url)
        page = fetch(url)
        for item in page["data"]:
            attrs = item["attributes"]
            doi = item["id"].lower()
            publisher = attrs.get("publisher") or ""
            if isinstance(publisher, dict):
                publisher = publisher.get("name", "")
            hits[doi] = (doi, " | ".join(t["title"] for t in attrs["titles"]),
                         attrs.get("url") or "", publisher, attrs.get("publicationYear"),
                         by_doi.get(doi, ""))
        url = page["links"].get("next")
    if len(hits) != page["meta"]["total"]:
        raise ValueError(f"Retrieved {len(hits)} unique DOIs, final API total {page['meta']['total']}. Retry the search.")
    return [hits[key] for key in sorted(hits)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--through", required=True, type=date.fromisoformat,
                        help="inclusive DOI registration cutoff (UTC)")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    try:
        hits = discover(args.through, read_csv(ROOT / "datasets.csv"))
        with NamedTemporaryFile("w", encoding="utf-8", newline="", dir=args.output.parent,
                                delete=False) as handle:
            temp = Path(handle.name)
            try:
                writer = csv.writer(handle, lineterminator="\n")
                writer.writerow(FIELDS)
                writer.writerows(hits)
                handle.close()
                temp.chmod(0o644)
                temp.replace(args.output)
            finally:
                temp.unlink(missing_ok=True)
    except (OSError, ValueError, KeyError) as error:
        sys.exit(str(error))
    print(f"Exported {len(hits)} dataset DOI candidates to {args.output}")


if __name__ == "__main__":
    main()
