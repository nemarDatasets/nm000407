# Absolute paths in `code/` (close-out, 3 Nov 2026)

The conversion scripts were run on Voyager (SDSC) inside Kubernetes Jobs and keep the paths of that environment. They are listed here instead of being edited, so the scripts stay exactly as run. To re-run a script, replace each path with the location named in the last column.

| file | line | path as written | what it is / what to use |
|---|---|---|---|
| `code/b3w5_build_normative.py` | 11 | `/voyager/ceph/groups/sdp190/bpinto/ieeg-nemar-20261005/work/c-normative` | campaign work directory on Voyager (source download / build output); replace with your own working directory |
