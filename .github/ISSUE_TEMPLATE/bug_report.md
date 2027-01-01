---
name: Installation or proposal bug
about: Report a failed install, a crash, or unexpected bounding boxes
---

Please send sensitive reports through SECURITY.md. Use a synthetic image and redact paths and private package indexes.

**Environment**
- OS and CPU, Python version, install command and package version or Git commit
- NumPy, SciPy, scikit-image and joblib versions

**Smallest example**
Include a short runnable example with image shape, dtype, colour order, mode and filter settings. For ordering issues, try `random_sort=False`.

**Expected and observed**
Include the relevant traceback or the first few boxes. If this is a regression, which revision last worked?
