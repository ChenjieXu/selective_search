# Release checklist

## Unreleased

The working version is 1.1.1.dev0. Size and fill use pixel area, black pixels have finite chromaticity, and single-mode searches avoid worker startup. The candidate boxes and their order can change. Preserve the commit and package versions when comparing experiments. The public 1.1.0 packages predate these fixes.

## Prepare

1. Choose an unused stable version. Replace the development version in this note, `setup.py` and `selective_search/meta.yaml` together. Keep the Conda build number at zero for a new version. Review both README files and the pinned examples before changing the recommended install command.
2. In a clean checkout and disposable Python environment, run these commands with the actual tag in place of `vX.Y.Z`.

```sh
python -m pip install build twine
python -m build
python -m twine check --strict dist/*
python -m pip install dist/*.whl
python -m pip check
python -I scripts/check_install.py vX.Y.Z
python -I -m unittest discover -s tests -v
```

3. From a separate clean checkout with Miniforge and conda-build, run `conda build selective_search --no-anaconda-upload`. The recipe uses the local checkout and tests a noarch package. Keep generated archives outside the source tree.
4. Verify that the GitHub secret `PYPI_PASSWORD` contains a project-scoped PyPI API token for the `__token__` user and `ANACONDA_TOKEN` permits uploading to the ChenjieXu channel. Never put tokens in a commit, release description or issue.

## Publish and recover

Tag the reviewed, green commit on master. Publishing a stable GitHub Release triggers a fresh wheel install and tests on all configured interpreters. Drafts and prereleases do not publish packages. The tag must equal `v` followed by the stable package version. PyPI receives the tested Python 3.12 job's wheel and source distribution. Conda builds and tests the same tagged source independently.

Check [PyPI](https://pypi.org/project/selective-search/), [Anaconda](https://anaconda.org/ChenjieXu/selective_search) and the release, then install each published build in a clean environment and run the isolated checks above from the same checkout. If one upload fails, inspect both registries and rerun only the failed job if its files are absent. Never move a public tag or overwrite an artifact. For a defective release, document the affected versions, direct users to a known working revision, and prepare a new patch version.
