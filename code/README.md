# Conversion code

## Shipped converter and provenance (Nov 2026)

Conversion script: `code/b3w5_build_normative.py`.

The file in this folder is a REDACTED copy of the campaign harness script, not a byte-identical one (origin paths: `W` = `/voyager/ceph/groups/sdp190/bpinto/ieeg-nemar-20261005` on Voyager, `P` = `projects/ieeg-nemar-handoff` in the campaign workspace):

| file | origin | sha256 of the original harness file | sha256 of the shipped copy | why |
|---|---|---|---|---|
| `code/b3w5_build_normative.py` | `W/harness/b3w5_build_normative.py` | `a3d818e7eec369ace70dfa4db409770060e0e2bdf0103dfa0a41800e81d2ec1a` | `a193870148750a7de55abb14d8c064be596642c8ac963a99d9e5ce1f239bf224` | conversion script (named in dataset_description.json GeneratedBy) |

### Redaction

Two text passages of the original script state the source processing date that the conversion itself removed from the EDF headers (the day of the header start date is set to 01): the module docstring (line 6) and the README template string that the script writes (line 226). In this copy both dates are replaced by `[processing date removed]`, so the repository does not carry the full date again. Nothing else differs: no statement, import, path or computation changed, and a `diff` of the two files shows exactly those two lines. The original file is kept unchanged on Voyager at the origin path, with the sha256 given above.

The harness copy is the version as of Nov 2026. It may have been edited after this dataset was converted; the dataset files, not a re-run, are the reference.

Third-party Python packages imported (not shipped): `numpy`. Every other import resolves to the Python standard library or to a file in this `code/` folder.

The script contains absolute paths of the conversion environment; `PATHS.md` lists each one and what to use instead. Apart from the redaction above, the script is unchanged.
