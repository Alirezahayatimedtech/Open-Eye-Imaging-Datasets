# Open Eye Imaging Datasets

A searchable catalog of **289 eye imaging resources** assembled on **December 4, 2026**. It covers retinal fundus photography, OCT and OCTA, slit-lamp and anterior-segment imaging, corneal topography, gonioscopy, ocular ultrasound, orbital CT and MRI, microscopy, surgical video, and close-up eye images for iris and gaze research. It includes human, animal, and synthetic imaging.

The repository contains dataset metadata and links to the original providers. Coverage is a dated snapshot of discoverable releases. The [catalog CSV](datasets.csv) records the provider, access route, file terms, and a source for reported counts where available.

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

There are **241 self-service records** across the first three routes. **139** have both a self-service route and a recognized open license recorded for the dataset files. `--open-license` matches file-level CC0, CC BY, CC BY-SA, ODC-BY, Apache, or MIT terms with a source link. Noncommercial, research-only, and custom terms can apply to self-service files. Review `terms_url` for the exact release and components you plan to use.

Counts retain their reported units, such as images, B-scans, volumes, or participants. Related releases may share images. Use `family_id`, `role`, and `notes` when assessing overlap. [Source and field details](SOURCES.md)

## Maintain the catalog

`datasets.csv` is generated from the pinned EyeDataHub export and [additions.csv](additions.csv). The source notes document inclusion criteria, attribution, and the rebuild procedure. [Sources and rebuild](SOURCES.md)
