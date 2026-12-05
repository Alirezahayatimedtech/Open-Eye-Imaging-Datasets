# Coverage audit

The December 2026 audit compared the catalog with every row in the five inventories below. Each row in the [inventory crosswalk](inventory_crosswalk.csv) identifies the source entry, its cited route, its catalog ID where established, and its disposition. A catalog match can still have restricted access. The [open-access export](../../open_access.csv) applies the access filter.

| Inventory | Entries | Matched | Related release only | Unresolved |
| --- | ---: | ---: | ---: | ---: |
| [Khan et al., global ophthalmic imaging review, Table 1](https://doi.org/10.1016/S2589-7500(20)30240-5) | 94 | 76 | 0 | 18 |
| [Krzywicki et al., fundus review, Table 1](https://www.mdpi.com/2077-0383/12/10/3587) | 120 | 61 | 33 | 26 |
| [Rozhyna et al., OCT review, Table A1](https://www.mdpi.com/2075-4418/14/15/1668) | 23 | 21 | 0 | 2 |
| [ESCRS Digital Health, Current Datasets](https://www.escrs.org/special-interest-groups/digital-health/current-datasets) | 10 | 9 | 0 | 1 |
| [IAPR TC4, Iris Datasets](https://iapr-tc4.org/iris-datasets/) | 23 | 23 | 0 | 0 |
| **Inventory entries** | **270** | **190** | **33** | **47** |

The inventories overlap. The unit in this table is a citation to a release, and several rows can refer to the same images. A related-release match identifies a parent collection or an overlapping or reprocessed distribution. Filter the crosswalk by `unresolved` to find the original links and the remaining evidence gaps. These include the historic Rotterdam cornea and DR archives, three RetinaCheck subsets, and Kaggle uploads with uncertain provenance.

## Discovery beyond the reviews

| Search | Retrieved | Scope and evidence |
| --- | ---: | --- |
| [DataCite candidate DOIs](datacite_candidates.csv) | 11,482 | Findable dataset DOIs matching the anatomy and modality title query, with an inclusive UTC registration cutoff of December 4, 2026. All cursor pages were read and checked against the reported total. |
| [Kaggle candidate listings](kaggle_candidates.csv) | 2,461 | Distinct platform IDs returned across 34 public searches. The log gives each query, page count and outcome. [Query log](kaggle_queries.csv) |
| [Hugging Face candidate listings](huggingface_candidates.csv) | 347 | Distinct public dataset repositories across the same 34 searches. [Query log](huggingface_queries.csv) |

Each search export uses its registry’s identifier. The same collection can have several DOIs, a Kaggle mirror, and a Hugging Face distribution. DataCite’s `exact_catalog_doi` links exact DOI matches only. A blank value can represent an alternate version, an alias, an out-of-scope record, or a new dataset. Search hits include clinical tables, image annotations, model files and unrelated word matches. The files preserve these leads for review. [DataCite API](https://support.datacite.org/docs/rest-api) · [Kaggle dataset search](https://github.com/Kaggle/kaggle-cli/blob/main/docs/datasets.md) · [Hugging Face Hub API](https://huggingface.co/docs/huggingface_hub/package_reference/hf_api)

The audit checked original publications, provider pages and deposit file listings for selected records. Examples include the 60 JPEGs inside the Jiang slit-lamp supplement, separate archives for DR1 and DR2, and the updated direct releases of CLOUD and OCTAGON. The [screening decisions](screening_decisions.csv) record specific false matches and holds. File transfer and archive contents remain untested for most catalog entries. [Jiang supplement](https://doi.org/10.1371/journal.pone.0201142.s001) · [DR1 and DR2](https://doi.org/10.6084/m9.figshare.953671.v3) · [CLOUD](https://zenodo.org/records/24424524) · [OCTAGON](https://zenodo.org/records/24341401)

A coverage percentage for the whole web cannot be calculated. Departmental sites, non-indexed archives, repositories without DOIs, and datasets described only in other languages can fall outside these searches. Provider access and releases change over time.

## Repeat the searches

Run these commands from the repository root. Each script uses the Python standard library. DataCite metadata and platform rankings can change between runs. Writing to a fresh directory preserves the reviewed snapshot.

```bash
mkdir -p /tmp/eye-discovery
python3 maintenance/discover.py --through 2026-12-04 --output /tmp/eye-discovery/datacite_candidates.csv
python3 maintenance/discover_platforms.py kaggle /tmp/eye-discovery
python3 maintenance/discover_platforms.py huggingface /tmp/eye-discovery
```

The platform command returns a nonzero status if a query ends early. Rerun it with `--resume` and the same output directory to retry those queries. Before promoting a lead, identify the original release and evidence for its image files, check for existing aliases and record the image access route.
