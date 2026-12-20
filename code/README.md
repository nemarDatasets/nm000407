# Conversion code

Conversion script: `code/build_normative_bids.py`.

This script repackages the preprocessed HUP EDF clips from Pennsieve Discover dataset 414 version 1 (DOI: `10.26275/xhte-d11l`) into BIDS iEEG derivative structure, writes BIDS sidecars from EDF headers and release metadata, and coarsens EDF header processing dates to 01 January of the year.

- Dependencies: Python 3 standard library and `numpy`.
- Configuration: set the `DATA_ROOT` environment variable to the local working directory containing the unpacked source release (see `code/PATHS.md`).
- The dataset files on disk are the authoritative reference.
