"""Search and validate the eye imaging dataset catalog using Python 3.10+."""

import argparse
import csv
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
FIELDS = (
    "id", "name", "modalities", "tasks", "keywords", "access", "license",
    "license_family", "terms_scope", "source_url", "access_url", "terms_url",
    "dataset_doi", "publication_url", "reported_count", "count_unit",
    "count_evidence_url", "role", "family_id", "provenance", "source_checked",
    "notes",
)
SELF_SERVICE = {"direct", "account", "clickthrough"}
ACCESS = SELF_SERVICE | {"controlled", "author_contact", "unknown"}
OPEN_LICENSES = {"cc0", "cc-by", "cc-by-sa", "odc-by", "apache", "mit", "gpl"}
TERMS_SCOPES = {"dataset_files", "challenge_participation", "mixed_components", "unknown"}


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != list(FIELDS):
            raise ValueError(f"{path.name} has unexpected columns")
        return list(reader)


def write_csv(rows, handle):
    writer = csv.DictWriter(handle, fieldnames=FIELDS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)


def parts(value):
    return set(value.split("|")) if value else set()


def open_license(row):
    return (
        row["license_family"] in OPEN_LICENSES
        and row["terms_scope"] == "dataset_files"
        and bool(row["terms_url"])
    )


def validate(rows):
    errors = []
    seen = {"id": set(), "dataset_doi": set()}
    if not rows:
        errors.append("catalog is empty")
    for number, row in enumerate(rows, 2):
        if set(row) != set(FIELDS) or any(value is None for value in row.values()):
            errors.append(f"line {number} has the wrong number of fields")
            continue
        key = row["id"] or f"line {number}"
        for field in ("id", "name", "modalities", "license", "license_family",
                      "terms_scope", "source_url", "role", "family_id", "provenance",
                      "source_checked"):
            if not row[field].strip():
                errors.append(f"{key} is missing {field}")
        if not re.fullmatch(r"[a-z0-9]+(?:[-_][a-z0-9]+)*", row["id"]):
            errors.append(f"{key} has an invalid id")
        for field, values in seen.items():
            value = row[field].strip().casefold()
            if not value:
                continue
            if value in values:
                errors.append(f"{key} repeats {field} {value}")
            values.add(value)
        if row["access"] not in ACCESS:
            errors.append(f"{key} has an unknown access value")
        if row["terms_scope"] not in TERMS_SCOPES:
            errors.append(f"{key} has an unknown terms scope")
        try:
            date.fromisoformat(row["source_checked"])
        except ValueError:
            errors.append(f"{key} has an invalid source check date")
        for field in ("modalities", "tasks", "keywords"):
            if any(not part or part != part.strip() for part in parts(row[field])):
                errors.append(f"{key} has an invalid list in {field}")
        for field in ("source_url", "access_url", "terms_url", "publication_url",
                      "count_evidence_url"):
            if row[field]:
                try:
                    url = urlsplit(row[field])
                    valid = (
                        url.scheme in {"http", "https"} and url.hostname
                        and not url.username and not url.password
                        and not any(ch.isspace() for ch in row[field])
                    )
                except ValueError:
                    valid = False
                if not valid:
                    errors.append(f"{key} has an invalid URL in {field}")
        count = row["reported_count"]
        if count and (
            not count.isascii() or not count.isdecimal()
            or not row["count_unit"] or not row["count_evidence_url"]
        ):
            errors.append(f"{key} has a count without a valid unit or source")
    return errors


def matches(row, args):
    search = " ".join(row[field] for field in ("id", "name", "keywords", "notes"))
    return (
        all(word in search.casefold() for word in args.query.casefold().split())
        and (not args.modality or bool(set(args.modality) & parts(row["modalities"])))
        and (not args.task or bool(set(args.task) & parts(row["tasks"])))
        and (not args.access or row["access"] in args.access)
        and (not args.self_service or row["access"] in SELF_SERVICE)
        and (not args.open_license or open_license(row))
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    search = commands.add_parser("search", help="filter catalog records")
    search.add_argument("query", nargs="?", default="", help="words to match")
    search.add_argument("--modality", action="append", help="exact modality token")
    search.add_argument("--task", action="append", help="exact task token")
    search.add_argument("--access", action="append", choices=sorted(ACCESS))
    search.add_argument("--self-service", action="store_true", help="no case-by-case approval")
    search.add_argument("--open-license", action="store_true", help="recognized open file terms")
    search.add_argument("--csv", action="store_true", help="write matching rows as CSV")
    show = commands.add_parser("show", help="show a record by exact ID")
    show.add_argument("id")
    commands.add_parser("summary", help="count records by access and modality")
    commands.add_parser("validate", help="check catalog structure and identifiers")
    args = parser.parse_args()
    try:
        rows = read_csv(ROOT / "datasets.csv")
    except (OSError, ValueError, csv.Error) as error:
        parser.exit(1, f"{error}\n")
    if args.command == "validate":
        errors = validate(rows)
        if errors:
            parser.exit(1, "\n".join(errors) + "\n")
        print(f"Validated {len(rows)} records.")
    elif args.command == "summary":
        print(f"Records\t{len(rows)}")
        print(f"Self-service with recorded open file terms\t{sum(open_license(row) and row['access'] in SELF_SERVICE for row in rows)}")
        for title, values in (
            ("Access", (row["access"] for row in rows)),
            ("Modality", (part for row in rows for part in parts(row["modalities"]))),
        ):
            print(f"\n{title}\tRecords")
            for label, count in sorted(Counter(values).items()):
                print(f"{label}\t{count}")
    elif args.command == "show":
        for row in rows:
            if row["id"] == args.id:
                for field, value in row.items():
                    if value:
                        print(f"{field}\t{value}")
                return
        parser.exit(1, f"Unknown dataset ID {args.id!r}\n")
    else:
        found = [row for row in rows if matches(row, args)]
        if args.csv:
            write_csv(found, sys.stdout)
        else:
            for row in found:
                print(row["id"], row["name"], row["access"], row["source_url"], sep="\t")


if __name__ == "__main__":
    main()
