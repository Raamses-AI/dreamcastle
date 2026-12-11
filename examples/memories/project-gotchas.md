# Topic: project-gotchas

_Environment and build gotchas for the xyz project. Verified against real runs; re-check after toolchain upgrades._

## 2026-12-08T14:22:01Z | verified | src: 01a26724-a5a1-7121-9330-2aeb82747911
The xyz build requires CUDA 12.4. The system CUDA is 12.2 and fails during
linking with "undefined reference to cuDNN 9 symbols". Fix: load the module
`module load cuda/12.4` before running `make`, or set
`CUDA_HOME=/usr/local/cuda-12.4`.

## 2026-12-08T15:03:44Z | asserted | src: 01a26724-a5a1-7121-9330-2aeb82747911
User prefers terse commit messages (subject only, no body) for this repo.
Stated when rejecting a long-form draft; not written down in a config file,
so re-confirm if it matters.

## 2026-12-09T09:12:30Z | uncertain | src: digest-20261209-0910.md
The `tests/integration` suite may require a running postgres on port 5433.
Inferred from a failure message mentioning a connection refused; never
confirmed by running the suite. Verify before relying on this.

## 2026-12-09T11:45:12Z | verified | src: 01a26724-a5a1-7121-9330-2aeb82747911
Dead end worth remembering: bumping numpy to 2.x in this project breaks
`xyz.core.sparse` at import time (ABI change in the C extension). Pinned to
1.26 in requirements.txt as a workaround; a real fix needs a rebuild of the
extension against numpy 2 headers.
