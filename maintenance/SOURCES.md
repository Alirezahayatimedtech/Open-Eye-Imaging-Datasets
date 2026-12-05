# Sources and catalog maintenance

## Provenance

The base catalog adapts **EyeDataHub 0.7.0**, by Pooya Khosravi, Parsa Riazi Esfehani, Andrew W. Browne, and Xiaohui Xie. The pinned release has an upstream search cutoff of August 2, 2026. Its catalog metadata are licensed under CC BY 4.0. This adaptation selects image-bearing records, renames and narrows fields, maps access and modality values, and adds or corrects records using provider pages and primary publications. The metadata license applies to imported catalog metadata. Each dataset's files carry the provider's terms. [Pinned release](https://github.com/pooyakhosravi/EyeDataHub/releases/tag/v0.7.0) · [Upstream attribution and licensing](https://github.com/pooyakhosravi/EyeDataHub/blob/0ce7144459a41e8be255fed7fa62c30416613e6b/README.md#citation-and-licences) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [Scientific archive](https://doi.org/10.5281/zenodo.21798623)

The December 4 pass used publisher data-availability statements and author or repository records to extend coverage beyond the pinned snapshot. Examples include widefield retinal photography, longitudinal retinal OCT, ocular ultrasound, paired whole-eye OCT, anterior segment datasets, and animal and organoid imaging. [CLARUS700 descriptor](https://www.nature.com/articles/s41597-026-08875-9) · [Macular-hole OCT deposit](https://doi.org/10.6084/m9.figshare.32605218) · [Oculo dataset card](https://huggingface.co/datasets/SankaraEyeHospital/Oculo) · [Whole-Eye OCT project](https://github.com/facebookresearch/rl_whole_eye_oct/) · [NASA OSD-679](https://data.nasa.gov/dataset/head-down-tilt-as-a-model-for-intracranial-and-intraocular-pressures-and-retinal-changes-d-6a461) · [Human retinal organoid atlas](https://zenodo.org/records/7561908)

## Inclusion

An entry represents a named release with a documented source for eye images, videos, volumes, or spatial imaging maps. The scope includes ophthalmic anatomy and adjacent orbital structures, synthetic imaging releases, and captured eye-region datasets. Annotation extensions qualify when their release provides images. Measurement tables, gaze traces, derived visualizations without ocular images, and code-only records fall outside the image catalog. A separately documented request route qualifies for discovery. The access field marks the requirement.

One row describes one release or a distinct component. Aliases and mirrors belong in the existing row. Overlapping datasets and distinct benchmark versions may produce multiple rows. Image transfer and archive contents were not checked for every imported entry. Some preferred API routes require authentication even where the provider also offers a browser download.

## Discovery sources

The [coverage audit](discovery/README.md) contains the row-level inventory reconciliation, search exports and screening decisions. The catalog includes image-bearing releases found outside EyeDataHub and corrects source routes and terms when the current provider identifies a change. PAPILA is distributed under GPL 3.0 or later, PALM has a CC0 image archive, and the latest release of the Figshare glaucoma OCT/fundus deposit directs applicants to the authors. [PAPILA](https://figshare.com/articles/dataset/PAPILA/14798004) · [PALM](https://doi.org/10.6084/m9.figshare.21299148.v1) · [Glaucoma OCT and fundus](https://doi.org/10.6084/m9.figshare.32051124.v3)

| Source | Coverage |
| --- | --- |
| [EyeDataHub](https://github.com/pooyakhosravi/EyeDataHub) | Pinned ophthalmology seed and provenance for imported records |
| [Global ophthalmic imaging review](https://pmc.ncbi.nlm.nih.gov/articles/PMC7618278/), [OCT review](https://pmc.ncbi.nlm.nih.gov/articles/PMC11312046/), [anterior segment review](https://doi.org/10.1097/j.jcrs.0000000000001538) | Historical inventories for discovering original releases |
| [Envision Portal](https://envisionportal.org/datasets), [NLM Dataset Catalog](https://datasetcatalog.nlm.nih.gov/) | Eye imaging and clinical data discovery. Verify actual file contents and access at the provider. |
| [Zenodo](https://zenodo.org/), [Figshare](https://figshare.com/), [Dryad](https://datadryad.org/), [Mendeley Data](https://data.mendeley.com/), [Hugging Face Datasets](https://huggingface.co/datasets) | Deposits, version records, licenses, and file listings |
| [Grand Challenge](https://grand-challenge.org/), [IEEE DataPort](https://ieee-dataport.org/), [FAIRhub](https://fairhub.io/datasets/) | Benchmarks and source access procedures |
| [NASA OSDR](https://osdr.nasa.gov/), [BioImage Archive](https://www.ebi.ac.uk/bioimage-archive/) | Animal imaging and ocular microscopy discovery |
| [IEEE iris and periocular resources](https://ieee-biometrics.org/resources/biometric-databases/ocular-iris-periocular/), [Notre Dame CVRL](https://cvrl-web.crc.nd.edu/projects/data/) | Iris, periocular, and near-eye dataset discovery |
| [ASRS Retina Image Bank](https://imagebank.asrs.org/), [Neuro-Ophthalmology Virtual Education Library](https://novel.utah.edu/), [EyeWiki image permissions](https://eyewiki.aao.org/Help%3AGetting_Started) | Educational image collections with item-specific or site-specific terms |

The source sweep uses modality and anatomy terms with `dataset`, `download`, `data availability`, and exact titles or identifiers. Search results are leads. A paper's open-access label applies to its publication and may differ from the image terms. Some named resources still need a file route before inclusion. [ASOCT-MSDC project](https://github.com/Johnny-creation/ASOCT-MSDC) · [OrbitCT-1K descriptor](https://www.nature.com/articles/s41597-026-08161-8)

## CSV fields

| Fields | Meaning |
| --- | --- |
| `id`, `name` | Stable catalog key and release title |
| `modalities`, `tasks`, `keywords` | Pipe-separated tokens. Modalities list the image-bearing components. |
| `access`, `source_url`, `access_url` | Recorded route, authoritative landing page, and optional alternate page for acquisition instructions |
| `license`, `license_family`, `terms_scope`, `terms_url` | Source-stated terms, normalized family, scope, and evidence link |
| `dataset_doi`, `publication_url` | Dataset identifier and associated paper where known |
| `reported_count`, `count_unit`, `count_evidence_url` | One sourced size with its unit. Blank when the upstream count or unit is unresolved. |
| `role`, `family_id` | Relationship hints such as current release, derivative, component, or atlas |
| `provenance`, `source_checked`, `notes` | Upstream source or primary-source addition, date of metadata review, and content or access details |

## Browse

Open [datasets.csv](../datasets.csv) in a spreadsheet, or run these commands with Python 3.10 or newer.

```bash
python3 maintenance/catalog.py summary
python3 maintenance/catalog.py search --modality as_oct
python3 maintenance/catalog.py search glaucoma --modality fundus --task segmentation
python3 maintenance/catalog.py search --modality oct --modality octa --self-service --open-license --csv
python3 maintenance/catalog.py show oculo
```

Repeat a modality or task option to match any of its values. Different filters apply together. `--csv` includes all fields. `summary` lists the modality tokens and counts per route.

## Image access and reuse

| Access value | What the documented route entails |
| --- | --- |
| `direct` | The source describes download without signing in. |
| `account` | The recorded route uses an account or API credentials. |
| `clickthrough` | The route requires accepting terms before obtaining files. |
| `controlled` | The route requires manual review, institutional access, or another provider-controlled step. |
| `author_contact` | A publication or project page documents a request to the creators. |
| `unknown` | The image release is documented and the current access requirements are unresolved. |

The open-access CSV contains the first three access categories. `--open-license` matches file-level CC0, CC BY, CC BY-SA, ODC-BY, Apache, MIT, or GPL terms with a source link. Noncommercial, research-only, and custom terms can apply to self-service files. Review `terms_url` for the exact release and components you plan to use.

Counts retain their reported units, such as images, B-scans, volumes, or participants. Related releases may share images. Use `family_id`, `role`, and `notes` when assessing overlap.

## Rebuild and validate

Run the commands below from the repository root. Add records or source corrections to [additions.csv](additions.csv). A row with an existing ID replaces that upstream row. Include the provider URL and record the access terms that apply to the images. Leave unresolved counts and evidence blank. Keep downloaded archives and credentials outside Git.

The rebuild reads a local copy of the exact pinned source export. The published `datasets.csv` is usable offline.

```bash
curl -fL -o /tmp/eyedatahub-0.7.0.json \
  https://raw.githubusercontent.com/pooyakhosravi/EyeDataHub/0ce7144459a41e8be255fed7fa62c30416613e6b/hub/catalog.json
python3 maintenance/build_catalog.py /tmp/eyedatahub-0.7.0.json
python3 maintenance/catalog.py validate
```

The default build writes `datasets.csv` and the filtered `open_access.csv`. The builder checks the pinned file's SHA-256, screens the source records, applies additions and validates records before exporting. The validator checks required values, URL syntax, count evidence, and duplicate IDs and DOIs.
