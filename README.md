# Open Eye Imaging Datasets

**[Download the open-access catalog (308 records)](open_access.csv).** Each row identifies a documented self-service route to eye images. **156** also have recorded open licenses for the image files. The [full catalog (396 records)](datasets.csv) includes resources with controlled, on-request, or unresolved access.

Coverage includes human, animal, and synthetic eye images across fundus photography, OCT and OCTA, slit-lamp imaging, corneal topography, ultrasound, orbital CT and MRI, microscopy, pathology slides, surgical video, and iris and gaze imaging. The repository stores metadata and links to image providers. The December 2026 audit traced 270 entries from five independent inventories and retained discovery results from DataCite, Kaggle and Hugging Face. **47 inventory entries remain unresolved.** [Coverage and outstanding entries](discovery/README.md)

## Browse

Open [datasets.csv](datasets.csv) in a spreadsheet, or run these commands with Python 3.10 or newer.

```bash
python3 catalog.py summary
python3 catalog.py search --modality as_oct
python3 catalog.py search glaucoma --modality fundus --task segmentation
python3 catalog.py search --modality oct --modality octa --self-service --open-license --csv
python3 catalog.py show oculo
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

Counts retain their reported units, such as images, B-scans, volumes, or participants. Related releases may share images. Use `family_id`, `role`, and `notes` when assessing overlap. [Source and field details](SOURCES.md)

## Maintain the catalog

`build_catalog.py` regenerates both catalogs from the pinned EyeDataHub export and [additions.csv](additions.csv). The search commands and discovery logs support repeat audits. [Sources and rebuild](SOURCES.md) · [Discovery results and commands](discovery/README.md)
