#!/usr/bin/env python3
"""b3w5 c-normative: BIDS-iEEG *derivative* dataset from Pennsieve 414 v1 (processed 30-s clips, Pattnaik/Ong et al.).
The release is processed data (bipolar montage, 60/120/180 Hz notch, downsampled to ~200-256 Hz, demeaned; paper Methods),
so the dataset is DatasetType=derivative. Per clip: sub-RIDxxxx/ieeg/sub-RIDxxxx_task-<stage>_run-<k>_ieeg.edf
(+ _ieeg.json, _channels.tsv, _channels.json). Only change to the EDF bytes: the header start date (a processing date,
[processing date removed]) gets day 01 (bytes 168-175 and the 'Startdate' token of the recording field); everything else byte-identical
(verified by comparing all other bytes). Non-EDF release files go byte-identical to sourcedata/pennsieve-414-v1/.
Usage: b3w5_build_normative.py"""
import csv, collections, glob, hashlib, json, os, re, shutil, sys

R = "/voyager/ceph/groups/sdp190/bpinto/ieeg-nemar-20261005/work/c-normative"
SRC = f"{R}/sourcedata_dl"
T = f"{R}/bids"
if os.path.exists(f"{T}/.nemar") or os.path.exists(f"{T}/.git"):
    sys.exit("tree already under NEMAR/git control; refusing to rebuild")
if os.path.exists(T):
    shutil.rmtree(T)
os.makedirs(T)

STAGE = {"W": ("wake", "Wakefulness (awake, eyes state not specified)"), "N2": ("sleepN2", "NREM stage N2 sleep"),
         "N3": ("sleepN3", "NREM stage N3 sleep"), "R": ("sleepREM", "REM sleep")}

# per-channel metadata (HUP rows) from combined_atlas_metadata.csv
meta = collections.defaultdict(dict)
subj_engel = {}
with open(f"{SRC}/files/metadata/combined_atlas_metadata.csv") as f:
    for row in csv.DictReader(f):
        if row["site"] != "HUP":
            continue
        meta[row["pt"]][row["name"]] = row
        subj_engel.setdefault(row["pt"], (row["engel_12"] or "n/a", row["engel_24"] or "n/a"))


def hdr(b):
    ns = int(b[252:256])
    lab = [b[256 + i * 16:256 + (i + 1) * 16].decode("latin1").strip() for i in range(ns)]
    base = 256 + ns * 16 + ns * 80
    dim = [b[base + i * 8: base + (i + 1) * 8].decode("latin1").strip() for i in range(ns)]
    base2 = 256 + ns * (16 + 80 + 8 + 8 + 8 + 8 + 8)
    pre = [b[base2 + i * 80: base2 + (i + 1) * 80].decode("latin1").strip() for i in range(ns)]
    base3 = 256 + ns * (16 + 80 + 8 + 8 + 8 + 8 + 8 + 80)
    spr = [int(b[base3 + i * 8: base3 + (i + 1) * 8]) for i in range(ns)]
    return dict(ns=ns, labels=lab, dim=dim, prefilt=pre, spr=spr, nrec=int(b[236:244]), dur=float(b[244:252]))


rows = []
subj_chans = {}
changed_bytes = collections.Counter()
for p in sorted(glob.glob(f"{SRC}/files/processed_eeg_final/*.edf")):
    m = re.fullmatch(r"(sub-RID\d+)_(W|N2|N3|R)_(\d+)\.edf", os.path.basename(p))
    sub, st, k = m.group(1), m.group(2), int(m.group(3))
    task, tdesc = STAGE[st]
    b = bytearray(open(p, "rb").read())
    orig = bytes(b)
    date = b[168:176].decode()
    assert re.fullmatch(r"\d\d\.\d\d\.\d\d", date), date
    b[168:170] = b"01"
    rid = b[88:168].decode("latin1")
    m2 = re.match(r"Startdate (\d\d)-([A-Z]{3})-(\d{4})", rid)
    if m2:
        b[88 + 10:88 + 12] = b"01"
    assert len(b) == len(orig) and b[:98] == orig[:98] and b[100:168] == orig[100:168] and b[170:] == orig[170:], p
    diff = [i for i in (98, 99, 168, 169) if b[i] != orig[i]]
    changed_bytes[len(diff)] += 1
    h = hdr(b)
    d = f"{T}/{sub}/ieeg"
    os.makedirs(d, exist_ok=True)
    stem = f"{sub}_task-{task}_run-{k + 1:02d}"
    open(f"{d}/{stem}_ieeg.edf", "wb").write(b)
    sig = [i for i, l in enumerate(h["labels"]) if l != "EDF Annotations"]
    sf = sorted({h["spr"][i] / h["dur"] for i in sig})
    assert len(sf) == 1, (p, sf)
    sf = sf[0]
    with open(f"{d}/{stem}_channels.tsv", "w") as o:
        o.write("name\ttype\tunits\tlow_cutoff\thigh_cutoff\tsampling_frequency\tstatus\tdescription\tregion\tsoz\tspike_rate\tresected\n")
        for i in sig:
            lab = h["labels"][i]
            mr = meta.get(sub, {}).get(lab, {})
            soz = "n/a"
            if mr:
                soz = "True" if "True" in (mr.get("ch1_soz"), mr.get("ch2_soz")) else ("False" if mr.get("ch1_soz") else "n/a")
            res = "n/a"
            if mr and (mr.get("ch1_resected") or mr.get("ch2_resected")):
                res = "True" if "True" in (mr.get("ch1_resected"), mr.get("ch2_resected")) else "False"
            sr = "n/a"
            if mr and mr.get("ch1_spike_rate") and mr.get("ch2_spike_rate"):
                sr = f"{(float(mr['ch1_spike_rate']) + float(mr['ch2_spike_rate'])) / 2:.4g}"
            o.write(f"{lab}\tMISC\t{h['dim'][i] or 'n/a'}\tn/a\tn/a\t{sf:g}\tgood\tbipolar intracranial derivation (ECoG or SEEG contact pair; electrode type not stated per channel in the source)\t{mr.get('final_label') or 'n/a'}\t{soz}\t{sr}\t{res}\n")
    json.dump({"TaskName": task, "TaskDescription": tdesc + "; interictal clip selected by the authors (SleepSEEG staging for sleep; artifact-free awake segment for wake); duration as in RecordingDuration.",
               "SamplingFrequency": sf, "PowerLineFrequency": 60, "RecordingDuration": h["nrec"] * h["dur"],
               "RecordingType": "continuous", "iEEGReference": "bipolar (adjacent contacts on the same electrode)",
               "SoftwareFilters": {"powerline_notch": {"type": "second-order IIR notch, quality factor 100, zero-phase", "frequencies_Hz": [60, 120, 180]},
                                   "downsampling": {"description": "from the original rate to the lowest integer factor above 200 Hz (e.g. 1024 -> 256 Hz, 500 -> 250 Hz)"},
                                   "demeaning": {"description": "channel mean removed"}},
               "MiscChannelCount": len(sig), "ECOGChannelCount": 0, "SEEGChannelCount": 0,
               "Manufacturer": "n/a", "iEEGGround": "n/a", "iEEGPlacementScheme": "clinically determined",
               "ElectrodeManufacturer": "Ad-Tech Medical Instruments"},
              open(f"{d}/{stem}_ieeg.json", "w"), indent=2)
    rows.append((sub, task, k + 1, sf, len(sig), h["nrec"] * h["dur"], hashlib.sha256(orig).hexdigest(), os.path.basename(p)))
    subj_chans.setdefault(sub, {})
    for i in sig:
        subj_chans[sub].setdefault(h["labels"][i], None)

# electrodes: one virtual 'electrode' per bipolar channel, at the coordinates the release gives for that bipolar pair
for sub, chans in subj_chans.items():
    d = f"{T}/{sub}/ieeg"
    with open(f"{d}/{sub}_electrodes.tsv", "w") as o:
        o.write("name\tx\ty\tz\tsize\tmm_x\tmm_y\tmm_z\tregion\n")
        for lab in chans:
            mr = meta.get(sub, {}).get(lab, {})
            g = lambda k: mr.get(k) if mr.get(k) not in (None, "", "nan") else "n/a"
            o.write(f"{lab}\t{g('mni_x')}\t{g('mni_y')}\t{g('mni_z')}\tn/a\t{g('mm_x')}\t{g('mm_y')}\t{g('mm_z')}\t{g('final_label')}\n")
    json.dump({"mm_x": {"Description": "Coordinate in the subject's native space as given in the release metadata (mm_x/mm_y/mm_z)", "Units": "mm"},
               "mm_y": {"Description": "see mm_x", "Units": "mm"}, "mm_z": {"Description": "see mm_x", "Units": "mm"},
               "region": {"Description": "final_label of the bipolar channel in the release metadata"}},
              open(f"{d}/{sub}_electrodes.json", "w"), indent=2)
    json.dump({"iEEGCoordinateSystem": "Other", "iEEGCoordinateUnits": "mm",
               "iEEGCoordinateSystemDescription": "x/y/z are the MNI coordinates the release gives for each bipolar channel (columns mni_x/mni_y/mni_z of files/metadata/combined_atlas_metadata.csv); the template variant is not stated in the release. Each row is a bipolar channel (virtual electrode), not a physical contact. n/a where the release gives no coordinates."},
              open(f"{d}/{sub}_coordsystem.json", "w"), indent=2)

chj = {"type": {"Description": "MISC: bipolar derivation of two intracranial contacts; the release does not state per channel whether the electrode is a subdural (ECoG) or depth (SEEG) electrode (cohort: 29 primarily ECoG, 76 primarily SEEG subjects; paper)."},
       "region": {"Description": "Anatomical label of the bipolar channel ('final_label' in files/metadata/combined_atlas_metadata.csv of the release)"},
       "soz": {"Description": "True if either contact of the pair was marked seizure-onset zone in the release metadata (ch1_soz/ch2_soz)"},
       "spike_rate": {"Description": "Mean of the two contacts' interictal spike rates given in the release metadata (ch1_spike_rate/ch2_spike_rate); units as in the release (not stated)"},
       "resected": {"Description": "True if either contact was in the resection zone per the release metadata (ch1_resected/ch2_resected); n/a when not given"}}
json.dump(chj, open(f"{T}/channels.json", "w"), indent=2)

subs = sorted({r[0] for r in rows})
bad = set()
try:
    import numpy as np
    bad = set(np.load(f"{SRC}/files/metadata/bad_sleep_stage_patients.npy", allow_pickle=True).tolist())
except Exception as e:
    print("npy", e)
with open(f"{T}/participants.tsv", "w") as o:
    o.write("participant_id\tsite\tengel_12mo\tengel_24mo\tflagged_bad_sleep_staging\n")
    for s in subs:
        e12, e24 = subj_engel.get(s, ("n/a", "n/a"))
        o.write(f"{s}\tHUP\t{e12}\t{e24}\t{'yes' if s in bad else 'no'}\n")
json.dump({"site": {"Description": "Recording centre", "Levels": {"HUP": "Hospital of the University of Pennsylvania"}},
           "engel_12mo": {"Description": "Engel outcome class at 12 months as given in the release metadata (engel_12); decimal subclasses (e.g. 1.1 = IA)"},
           "engel_24mo": {"Description": "Engel outcome class at 24 months as given in the release metadata (engel_24)"},
           "flagged_bad_sleep_staging": {"Description": "Listed in files/metadata/bad_sleep_stage_patients.npy of the release"}},
          open(f"{T}/participants.json", "w"), indent=2)

SD = f"{T}/sourcedata/pennsieve-414-v1"
for p in glob.glob(f"{SRC}/**/*", recursive=True):
    if os.path.isfile(p) and not p.endswith(".edf"):
        dst = f"{SD}/{os.path.relpath(p, SRC)}"
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(p, dst)
shutil.copy2(f"{R}/pennsieve_414_v1_listing.tsv", f"{SD}/pennsieve_listing_sha256.tsv")
with open(f"{SD}/edf_mapping.tsv", "w") as o:
    o.write("participant_id\ttask\trun\tsampling_frequency\tn_channels\tduration_s\toriginal_sha256\toriginal_file\n")
    for r in rows:
        o.write("\t".join(map(str, r)) + "\n")

open(f"{T}/.bidsignore", "w").write("sourcedata/\n")
man = json.load(open(f"{SRC}/manifest.json"))
authors = [c["first_name"] + " " + c["last_name"] for c in man["contributors"]]
dd = {"Name": "Normative iEEG sleep and wake atlases (HUP processed clips)",
      "BIDSVersion": "1.10.0", "DatasetType": "derivative",
      "License": "CC-BY-NC-SA-4.0",
      "Authors": authors,
      "Acknowledgements": "Pennsieve record (doi:10.26275/xhte-d11l) published 2024-10-07 by Penn CNT, The University of Pennsylvania.",
      "HowToAcknowledge": "Cite the dataset (https://doi.org/10.26275/xhte-d11l) and Ong, Pattnaik et al., 'Normative intracranial EEG highlights epileptic abnormalities across wakefulness and sleep', medRxiv 2025, https://doi.org/10.1101/2025.09.10.25335533. The release asks users of the MNI-derived parts to also cite Frauscher et al. 2018 (Brain, doi:10.1093/brain/awy035), Frauscher et al. 2018 (Ann Neurol, doi:10.1002/ana.25304) and von Ellenrieder et al. 2019 (Ann Neurol, doi:10.1002/ana.25651).",
      "Funding": ["B.L. received funding from NINDS grants R01-NS-125137 and DP1-NS-122038, Jonathan and Bonnie Rothberg, the Mirowski Family Foundation and Neil and Barbara Smit.",
                  "W.K.S.O received funding from NSF-GRFP DGE-1845298.",
                  "N.S. was supported by the National Institute Of Neurological Disorders And Stroke of the National Institutes of Health under award number K99NS138680.",
                  "K.A.D. received funding from NINDS R01-NS-116504.",
                  "E.C.C. received support from the National Institute of Neurological Disorders and Stroke (NINDS; NINDS K23 NS121401-01A1) and the Burroughs Wellcome Fund."],
      "EthicsApprovals": ["The Institutional Review Board of the University of Pennsylvania gave ethical approval for this work."],
      "ReferencesAndLinks": ["https://doi.org/10.26275/xhte-d11l", "https://discover.pennsieve.io/datasets/414/version/1",
                             "https://doi.org/10.1101/2025.09.10.25335533", "https://github.com/penn-cnt/Pattnaik-sleep-atlas",
                             "https://doi.org/10.1093/brain/awy035", "https://doi.org/10.1002/ana.25304", "https://doi.org/10.1002/ana.25651"],
      "Keywords": ["epilepsy", "normative", "seeg", "ieeg", "sleep", "ecog"],
      "GeneratedBy": [{"Name": "Pattnaik-sleep-atlas preprocessing (data authors)", "CodeURL": "https://github.com/penn-cnt/Pattnaik-sleep-atlas",
                       "Description": "Per the paper (Methods): 12-h night-time recordings staged with SleepSEEG; the 30-s interval at the midpoint of the longest continuous run of each stage selected; awake clips selected outside the night period (artifact-free, away from seizures, >=24 h after implantation); scalp/EKG channels removed; artifact channels removed; bipolar re-referencing; 60/120/180 Hz IIR notch (Q=100, zero-phase); downsampling to the lowest factor above 200 Hz; channel mean removed."},
                      {"Name": "NEMAR repackaging (b3w5_build_normative.py)", "Description": "Renamed clips to BIDS, wrote sidecars from the EDF headers and the release metadata, set the day of the EDF header processing date to 01; no signal change."}],
      "SourceDatasets": [{"DOI": "doi:10.26275/xhte-d11l", "URL": "https://discover.pennsieve.io/datasets/414/version/1", "Version": "1"}]}
json.dump(dd, open(f"{T}/dataset_description.json", "w"), indent=2, ensure_ascii=False)

n_by_task = collections.Counter(r[1] for r in rows)
tot_h = sum(r[5] for r in rows) / 3600
pv = open(f"{SRC}/readme.md").read().strip()
readme = f"""# Normative iEEG sleep and wake atlases: processed HUP clips (derivative dataset)

## Overview
NEMAR redistribution of Pennsieve Discover dataset 414, version 1 (doi:10.26275/xhte-d11l; Penn CNT; licence on the record:
"Creative Commons Attribution - NonCommercial-ShareAlike", written here as CC-BY-NC-SA-4.0). It accompanies
Ong, Pattnaik et al., "Normative intracranial EEG highlights epileptic abnormalities across wakefulness and sleep"
(medRxiv 2025, doi:10.1101/2025.09.10.25335533).

**This is a processed-data (derivative) dataset.** The EDF clips are the authors' preprocessed signals (bipolar montage,
powerline notch, downsampled, demeaned); the raw recordings are not part of the release.

Release description (verbatim): {pv}

## Contents
- {len(subs)} participants (sub-RID####, the Penn research IDs used by the authors), {len(rows)} clips, {tot_h:.2f} h in total.
  Clips per state: {dict(n_by_task)}. File name: `sub-<id>/ieeg/sub-<id>_task-<state>_run-<k>_ieeg.edf`, where `state` is
  `wake`, `sleepN2`, `sleepN3` or `sleepREM` (release codes W, N2, N3, R) and `k` = release clip index + 1.
  The original file name of each clip is in `sourcedata/pennsieve-414-v1/edf_mapping.tsv`.
- `_channels.tsv`: bipolar channel names from the EDF, units and sampling rate from the EDF header, plus per-channel
  region, seizure-onset-zone flag, mean spike rate and resection flag from the release metadata (see channels.json).
- `participants.tsv`: Engel outcome at 12 and 24 months (release metadata) and the authors' 'bad sleep staging' flag.
- `sourcedata/pennsieve-414-v1/`: every non-EDF file of the release, byte-identical: `files/features/all_features.npz`
  (band power / coherence features, normative z-scores; dims documented in the npz), `files/metadata/`
  (`combined_atlas_metadata.csv`: per-bipolar-channel MNI/mm/voxel coordinates, atlas regions, SOZ, spike rates,
  resection and Engel for HUP and the MNI Open iEEG Atlas channels; `normative_parameters.json`; `resected_channels.pkl`;
  `bad_sleep_stage_patients.npy`), `files/processed_eeg_final/existing_files.csv` and `empty_files.txt` (the authors'
  lists of written and empty clips), the Pennsieve readme, manifest, changelog, banner and file records, and the Pennsieve
  file listing with checksums.

## Processing (from the paper's Methods)
Night-time (8 PM-8 AM) 12-h recordings at least 24 h after implantation without clinical seizures were staged in 30-s
epochs with SleepSEEG; for each stage the 30-s interval at the midpoint of the longest continuous run was selected. Awake
clips were selected outside the night period: artifact free, 2 h before seizure onset, 2/6/12 h before
subclinical/focal/generalized seizures, minimal interictal spikes, at least 24 h after implantation. Scalp and EKG
channels and artifact-dominated channels were removed; bipolar re-referencing between adjacent contacts; second-order IIR
notch (Q=100) at 60, 120 and 180 Hz, zero phase; downsampling to the lowest factor above 200 Hz; channel mean removed.
Recording sampling rates were 256-1024 Hz before processing.

## Changes made for NEMAR
Clips renamed to BIDS and sidecars written. In each EDF only the day of the header start date was set to 01 (the date is
the authors' processing date, [processing date removed]); all other bytes are unchanged. SHA-256 of every original EDF is in
`edf_mapping.tsv`.

## Privacy
EDF patient field is `X X X X` in the release. No names, hospital record numbers or acquisition dates are present; the only
date (EDF processing date) keeps year and month with day 01. Subject codes are the authors' research IDs.

## Ethics approval
medRxiv author declarations of the paper: "The Institutional Review Board of the University of Pennsylvania gave ethical
approval for this work."

## Funding
Verbatim from the paper's Funding statement (see dataset_description.json).

## Licence
CC-BY-NC-SA-4.0 (Pennsieve licence field: "Creative Commons Attribution - NonCommercial-ShareAlike"). Non-commercial use only.
"""
open(f"{T}/README.md", "w").write(readme)
open(f"{T}/CHANGES", "w").write("1.0.0 2026-10-08\n  - NEMAR redistribution of Pennsieve Discover dataset 414 v1 (doi:10.26275/xhte-d11l) as a BIDS derivative dataset.\n")
print("built", T, "clips", len(rows), "subjects", len(subs), "changed-bytes histogram", dict(changed_bytes), "hours", round(tot_h, 2))
