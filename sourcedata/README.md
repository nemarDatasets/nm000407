# sourcedata

Original release files of the source dataset, as far as they can be redistributed.

## Release files stored under their release names (added 2026-10-11)

3151 release files of Pennsieve dataset 414 version 1 (https://discover.pennsieve.io/datasets/414/version/1) are listed under `sourcedata/pennsieve-414-v1/files/processed_eeg_final/` with their release paths.
They take no extra storage: each is a git-annex pointer to the same content as the BIDS file named in
`sourcedata/SOURCEDATA_POINTERS.tsv`.

- 0 are `identical`: byte for byte the released file.
- 3151 are `scrubbed`: the privacy-scrubbed copy used in the BIDS part, not the released bytes. The EDF clips differ from the release only in the header start date (day and month set to 01 January, year and time kept; header bytes 98-99, 101-103, 168-169 and 171-172); `edf_mapping.tsv` gives the SHA-256 of each original.

The unscrubbed originals are not redistributed here; they remain available from the public source.
