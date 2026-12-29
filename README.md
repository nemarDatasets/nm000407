[![DOI](https://img.shields.io/badge/DOI-10.82901%2Fnemar.nm000407-blue)](https://doi.org/10.82901/nemar.nm000407)

# Normative iEEG sleep and wake atlases

## Overview
NEMAR redistribution of Pennsieve Discover dataset 414, version 1 (doi:10.26275/xhte-d11l; Penn CNT; licence on the record:
"Creative Commons Attribution - NonCommercial-ShareAlike", written here as CC-BY-NC-SA-4.0). It accompanies
Ong, Pattnaik et al., "Normative intracranial EEG highlights epileptic abnormalities across wakefulness and sleep"
(medRxiv 2025, doi:10.1101/2025.09.10.25335533).

**This is a processed-data (derivative) dataset.** The EDF clips are the authors' preprocessed signals (bipolar montage,
powerline notch, downsampled, demeaned); the raw recordings are not part of the release.

Release description (verbatim): Data for the manuscript titled "Normative intracranial EEG highlights epileptic abnormalities across wakefulness and sleep"

Code is available on Github and upon request.

Data consists of processed EEG clips, z-scores computed from sleep and awake normative atlases, and associated deidentified metadata.

Some data is derived from the Open MNI iEEG Atlas, if using this data, please also cite the MNI group accordingly:

Frauscher, B. et al., 2018. Atlas of the normal intracranial electroencephalogram: Neurophysiological awake activity in different cortical areas. Brain. https://doi.org/10.1093/brain/awy035

Frauscher B, et al., 2018. High frequency oscillations in the normal human brain. Annals of Neurology. https://doi.org/10.1002/ana.25304

von Ellenrieder N, et al., 2019. How the human brain sleeps: Direct cortical recordings from normal human sleep. Annals of Neurology. https://doi.org/10.1002/ana.25651

## Clip selection (HUP cohort only)
All 3,151 clips and all 108 participants come from the Hospital of the University of Pennsylvania (HUP) cohort: every
processed EDF clip in the Pennsieve release is included, and none was left out. The release's atlas also uses channels
from the MNI Open iEEG Atlas (1,772 channels from 106 patients in `combined_atlas_metadata.csv`). The release has no EDF
clips for those patients, so they are not participants here and no MNI recordings are included. The z-scores, atlas
tables and other release files are not included either. The authors chose the clips; the criteria are under Processing.

## Contents
- 108 participants (sub-RID####, the Penn research IDs used by the authors), 3151 clips, 22.32 h in total.
  Clips per state: {'sleepN2': 925, 'sleepN3': 803, 'wake': 945, 'sleepREM': 478}. File name: `sub-<id>/ieeg/sub-<id>_task-<state>_run-<k>_ieeg.edf`, where `state` is
  `wake`, `sleepN2`, `sleepN3` or `sleepREM` (release codes W, N2, N3, R) and `k` = release clip index + 1.
  The original release files are on the Pennsieve record (see Source).
- `_channels.tsv`: bipolar channel names from the EDF, units and sampling rate from the EDF header, plus per-channel
  region, seizure-onset-zone flag, mean spike rate and resection flag from the release metadata (see channels.json).
- `participants.tsv`: Engel outcome at 12 and 24 months (release metadata) and the authors' 'bad sleep staging' flag.
- The release's source files (features, atlas metadata tables, original EDF clips) are not part of this NEMAR copy; get them from the Pennsieve record (see Source).

## Processing (from the paper's Methods)
Night-time (8 PM-8 AM) 12-h recordings at least 24 h after implantation without clinical seizures were staged in 30-s
epochs with SleepSEEG; for each stage the 30-s interval at the midpoint of the longest continuous run was selected. Awake
clips were selected outside the night period: artifact free, 2 h before seizure onset, 2/6/12 h before
subclinical/focal/generalized seizures, minimal interictal spikes, at least 24 h after implantation. Scalp and EKG
channels and artifact-dominated channels were removed; bipolar re-referencing between adjacent contacts; second-order IIR
notch (Q=100) at 60, 120 and 180 Hz, zero phase; downsampling to the lowest factor above 200 Hz; channel mean removed.
Recording sampling rates were 256-1024 Hz before processing.

## Changes made for NEMAR
Clips renamed to BIDS and sidecars written. In each EDF only the header start date was changed: day and month set to 01 January,
year and time kept (the date is the authors' processing date, June 2024); all other bytes are unchanged. 

## Privacy
EDF patient field is `X X X X` in the release. No names, hospital record numbers or acquisition dates are present; the only
date (EDF processing date) keeps its year only (day and month set to 01 January). Subject codes are the authors' research IDs.

## Overlap with other datasets
Some participants probably also appear, under other codes, in other public datasets from the same hospital (OpenNeuro ds004100, NEMAR nm001508 and nm000438). Do not treat these datasets as independent samples.

## Source
Pennsieve Discover dataset 414, version 1: https://discover.pennsieve.io/datasets/414/version/1 (doi:10.26275/xhte-d11l).

## Ethics
medRxiv author declarations of the paper: "The Institutional Review Board of the University of Pennsylvania gave ethical
approval for this work."

## Funding
Verbatim from the paper's Funding statement (see dataset_description.json).

## Licence
CC-BY-NC-SA-4.0 (Pennsieve licence field: "Creative Commons Attribution - NonCommercial-ShareAlike"). Non-commercial use only.

## Consent and sharing scope
This is a redistribution of a public Pennsieve Discover release (dataset 414, version 1, CC-BY-NC-SA-4.0) that the
depositors published for open download; no additional consent was collected for this copy. Its sharing scope is the
same as the source's: public, non-commercial, with attribution and share-alike. Recording dates are reduced to the year
(EDF start dates are the authors' processing date, set to 01 January 2024). The Pennsieve cover image (banner.jpg) is not included.

## Low-amplitude channels in sub-RID0068 (checked 17 Oct 2026)

In sub-RID0068 most channels are very small: robust SD after a 1 Hz high-pass has a median of 0.35-0.39 µV (10th percentile 0.18 µV) in both wake runs, against 17-63 µV in the other subjects checked; a minority of its channels are normal (90th percentile 26-93 µV), and three hippocampal bipolar channels are constant. The EDF headers of RID0068 have the same calibration as the other subjects (physical dimension uV, ±410-924 µV for ±32767 counts, 0.056-0.062 µV per count), so this is not a header scale error that can be corrected here; it is how the normative-atlas source delivered these channels. Treat RID0068 amplitudes with caution (exclude or normalise per channel).

## Constant channels

Six channels hold one constant value for the whole clip and are marked `bad`, with the reason in `channels.tsv`, all in `task-wake` run 01: `PP05-PP06` in sub-RID0014, `LL07-LL08` in sub-RID0058, `ROF05-ROF06` in sub-RID0063, and `HIPP01-HIPP02`, `HIPP02-HIPP03` and `HIPP03-HIPP04` in sub-RID0068. In sub-RID0018 wake run 07, six more channels vary by less than 1% of the clip's median channel and stay `good`; check them before use: `LA01-LA02`, `LA02-LA03`, `LA03-LA04`, `LPF01-LPF02`, `LPF02-LPF03` and `LPF03-LPF04`.

## Channel types (Oct 2026)

Every channel in `channels.tsv` is typed `MISC`. Each channel is a bipolar derivation of two adjacent contacts on one
electrode, and the release (Pennsieve 414 v1: EDF headers, `combined_atlas_metadata.csv`, `normative_parameters.json`) does
not state, per channel or per subject, whether the electrode is a subdural grid/strip (ECOG) or a depth electrode (SEEG);
the paper gives cohort totals only (29 subjects primarily ECoG, 76 primarily SEEG; see `channels.json`). No type is
guessed from channel names. Use `MISC` channels as intracranial bipolar derivations; take ECOG vs SEEG from another source
if needed. (Point raised in an external review, Oct 2026; checked against the release metadata, which has no electrode-type
column.)

## Recording specifications
- **Modality / datatype:** intracranial EEG (`ieeg`, BIDS derivative dataset).
- **Subjects & recordings:** 108 participants (`sub-RID####`), 3,151 processed EDF clips (22.32 h total across 4 tasks: `wake` 945, `sleepN2` 925, `sleepN3` 803, `sleepREM` 478).
- **Clip length:** 2,363 clips last 24 s (all 250 and 256 Hz files) and 788 last 30 s (all 204 Hz files). The paper describes 30-s intervals; the lengths here are those of the released EDF files.
- **Sampling rates:** 204 Hz (788 clips), 250 Hz (541) and 256 Hz (1,822), as written in the EDF headers. In the 204 Hz files, residual 60 Hz mains interference appears at 59.8 Hz (one clip checked per subject), which suggests a true rate near 204.8 Hz (1024/5). The header value is kept.
- **Channel counts:** 2 to 207 bipolar channels per recording (median 104; the most common count is 84 channels, in 139 recordings), typed `MISC` in `*_channels.tsv` because the source release does not give per-channel ECoG or SEEG labels.
- **Events:** No `*_events.tsv` files are included; each recording is an authors-selected interictal wake or sleep-stage clip identified by the `task-` entity.

## Directory layout
- `dataset_description.json`, `README.md`, `CHANGES`, `LICENSE`, `participants.tsv`, `participants.json`, `channels.json`: BIDS root metadata and official CC-BY-NC-SA-4.0 license text.
- `sub-RID####/ieeg/`: 108 subject folders containing 3,151 `*_ieeg.edf` recordings with per-file `*_ieeg.json` and `*_channels.tsv` sidecars.
- `code/`: BIDS conversion script (`code/build_normative_bids.py`, `code/README.md`, `code/PATHS.md`).
- `derivatives/neuralreport/`: automated signal-quality summary (`report.html`, `summary.json`, `dataset_description.json`, `README.md`).

## Citation
Cite the Pennsieve Discover dataset (Akash Pattnaik & Brian Litt, 2024, https://doi.org/10.26275/xhte-d11l, version 1) and Ong, Pattnaik et al. (medRxiv 2025, https://doi.org/10.1101/2025.09.10.25335533), along with the MNI Open iEEG Atlas references listed in Overview above when using MNI-derived components.
