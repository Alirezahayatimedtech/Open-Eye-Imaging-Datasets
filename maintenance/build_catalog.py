"""Rebuild datasets.csv from the pinned EyeDataHub export and local additions."""

import argparse
import hashlib
import json
from pathlib import Path
from tempfile import NamedTemporaryFile

from catalog import FIELDS, ROOT, SELF_SERVICE, read_csv, validate, write_csv

UPSTREAM_VERSION = "0.7.0"
UPSTREAM_SHA256 = "14ff7b4b1f97a42f03c711dc3fe6f46cdb81a1ee36de80fc90a42bee467119bb"
NONIMAGING = {
    "biometry", "electrophysiology", "genomics", "omics", "pupillometry", "tabular",
    "text", "visual_field",
}
EXCLUDED_RECORDS = {
    # These deposits describe imaging but provide measurements, signals, or unrelated images.
    "corneal_nerve_parkinsons",  # The Figshare release contains a measurements workbook only.
    "asd_eye_tracking", "casia2_as_oct_repeatability", "casia2_keratometric_astigmatism",
    "dryad_bariatric_ophthalmology", "dryad_corneal_biomechanics_prostaglandin",
    "dryad_diabetes_retinal_capillary", "dryad_gca_optic_nerve_dwi",
    "dryad_huntingtons_retinal_oct", "dryad_iris_surface_features",
    "dryad_namd_oct_longitudinal", "dryad_pediatric_corneal_endothelium",
    "dryad_preeclampsia_ocular_octa", "dryad_pvd_diagnostic_oct",
    "glaucoma_eye_movements", "mendeley_biomechanical_properties_adult_patients_high_myopia",
    "mendeley_code_manuscript_fixational_eye_movements_as",
    "mendeley_corneal_higher_order_aberrations_stevens_johnson",
    "mendeley_corneal_refractive_parameters_age_patients_without",
    "mendeley_digital_holograms_rbcs_glaucoma_patients_healthy",
    "mendeley_efficacy_combined_orthokeratology_0_01_atropine",
    "mendeley_et_pd_vis_eye_tracking_visualization",
    "mendeley_post_intravitreal_injection_ciprofloxacin_conjunctival_flora",
    "natural_scene_eye_tracking_collection", "pimd_visual_preference_eye_tracking",
    "pupillometry_eeg_fmri_salience", "retinal_optic_flow_locomotion",
    "spectrosense_pupil_light_exposure",
    # These releases have no confirmed image-file distribution.
    "dryad_sbcc2fr6n", "eyecare_100k", "mendeley_dme_classification_fundus_imaging_vision_transformers",
}
IMAGE_ANNOTATION_RELEASES = {"cadis", "insegcat", "itec_iris_pupil", "refuge1_multirater", "rite"}
MODALITY_OVERRIDES = {
    "age_challenge": ("as_oct",),
    "as_oct_keratitis": ("as_oct",),
    "dryad_cornea_oct_pentacam": ("as_oct",),
    "mcoa": ("as_oct", "external_eye"),
    "mendeley_human_foveal_cone_topography_preferred_retinal": ("adaptive_optics",),
    "mendeley_two_photon_excited_fluorescence_scanning_laser": ("adaptive_optics",),
    "slid": ("slit_lamp", "external_eye"),
}
SOURCE_OVERRIDES = {
    "age_challenge": {"source_url": "https://age.grand-challenge.org/Details/"},
    "drishti_gs": {
        "source_url": "https://cvit.iiit.ac.in/projects/mip/drishti-gs/mip-dataset2/Dataset_description.php",
        "access_url": "https://cvit.iiit.ac.in/mip/datasets.html",
        "terms_url": "https://cvit.iiit.ac.in/projects/mip/drishti-gs/mip-dataset2/Terms.php",
        "count_evidence_url": "https://cvit.iiit.ac.in/projects/mip/drishti-gs/mip-dataset2/Dataset_description.php",
        "access": "author_contact",
        "source_checked": "2026-12-04",
    },
    "fives": {
        "source_url": "https://figshare.com/articles/figure/FIVES_A_Fundus_Image_Dataset_for_AI-based_Vessel_Segmentation/19688169",
        "access_url": "",
        "access": "direct",
        "source_checked": "2026-12-04",
    },
    "messidor2": {
        "access": "clickthrough",
        "source_checked": "2026-12-04",
    },
    "olives": {"access": "direct", "source_checked": "2026-12-04"},
}
ACCESS_MAP = {
    "anonymous_direct": "direct",
    "self_service_authenticated": "account",
    "self_service_clickthrough": "clickthrough",
    "controlled_or_manual": "controlled",
    "author_contact": "author_contact",
}


def join(values):
    return "|".join(sorted(set(values)))


def convert(source, modalities):
    id_ = source["record_id"]
    count = source["num_samples"]
    unit = source["item_count_unit"]
    count_evidence = source["item_count_evidence_url"]
    publication = source["associated_publication_doi"]
    access = ACCESS_MAP[source["access_friction"]]
    if any(source[field] for field in ("requires_manual_approval", "requires_payment")):
        access = "controlled"
    row = dict.fromkeys(FIELDS, "")
    row.update(
        id=id_,
        name=source["canonical_name"].strip(),
        modalities=join(modalities),
        tasks=join(source["tasks"]),
        keywords=join(source["tags"]),
        access=access,
        license=source["source_terms"] or "Unknown",
        license_family=source["license_family"],
        terms_scope=source["terms_scope"],
        source_url=source["source_landing_page_url"],
        access_url=source["preferred_route_url"] or "",
        terms_url=source["terms_evidence_url"] or "",
        dataset_doi=source["dataset_doi"] or "",
        publication_url=f"https://doi.org/{publication}" if publication else "",
        role=source["resource_role"],
        family_id=source["dataset_family_id"],
        provenance=f"EyeDataHub {UPSTREAM_VERSION}",
        source_checked=source["source_check_date"],
        notes=" ".join(f"{source['description']} {source['notes']}".split()),
    )
    if count and unit != "unknown" and count_evidence:
        row.update(reported_count=str(count), count_unit=unit, count_evidence_url=count_evidence)
    row.update(SOURCE_OVERRIDES.get(id_, {}))
    return row


def build(upstream_path):
    raw = upstream_path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != UPSTREAM_SHA256:
        raise ValueError("Input does not match the pinned EyeDataHub export. See maintenance/SOURCES.md.")
    records = json.loads(raw)["records"]
    rows = {}
    for source in records:
        id_ = source["record_id"]
        modalities = MODALITY_OVERRIDES.get(id_, set(source["modalities"]) - NONIMAGING)
        if source["primary_category"] in NONIMAGING or not modalities or id_ in EXCLUDED_RECORDS:
            continue
        if source["resource_role"] == "annotation_layer" and id_ not in IMAGE_ANNOTATION_RELEASES:
            continue
        rows[id_] = convert(source, modalities)
    additions = read_csv(ROOT / "maintenance" / "additions.csv")
    errors = validate(additions)
    if errors:
        raise ValueError("\n".join(errors))
    rows.update((row["id"], row) for row in additions)
    result = sorted(rows.values(), key=lambda row: row["id"])
    errors = validate(result)
    if errors:
        raise ValueError("\n".join(errors))
    return result


def write_output(rows, path):
    with NamedTemporaryFile(
        mode="w", encoding="utf-8", newline="", dir=path.parent, delete=False,
    ) as handle:
        temporary = Path(handle.name)
        try:
            write_csv(rows, handle)
            handle.close()
            temporary.chmod(0o644)
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("upstream", type=Path, help="pinned EyeDataHub hub/catalog.json")
    parser.add_argument("--output", type=Path, default=ROOT / "datasets.csv")
    parser.add_argument("--self-service-output", type=Path, help="also export self-service records to this path")
    args = parser.parse_args()
    subset = args.self_service_output
    if subset is None and args.output.resolve() == ROOT / "datasets.csv":
        subset = ROOT / "open_access.csv"
    if subset is not None and subset.resolve() == args.output.resolve():
        parser.error("The full catalog and the self-service export need different output paths.")
    try:
        rows = build(args.upstream)
        write_output(rows, args.output)
        if subset is not None:
            write_output((row for row in rows if row["access"] in SELF_SERVICE), subset)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    print(f"Wrote {len(rows)} records to {args.output}")


if __name__ == "__main__":
    main()
