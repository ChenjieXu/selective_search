# Release checklist

## 1.2.0 upgrade notes

- Region size and fill now use pixel count. Black pixels have finite chromaticity. Near-constant hues no longer fail when NumPy cannot construct distinct histogram edges. Expect differences from 1.1.0 in the candidate boxes and their order.
- Each colour and scale pair shares its initial segmentation and features. Cropped masks and a priority queue replace repeated full scans. Similarity ties retain the last inserted pair. The optional keyword `n_jobs=1` limits concurrent segmentation work.
- Run `python examples/merges.py` from the checkout for an offline walkthrough. The demonstration uses generated rectangles and requires no extra packages.
- Record the source revision, dependency versions, input size, filtering and random-order setting for reproducible experiments.

## Prepare

1. In **Actions → Publish distributions → Run workflow**, select the branch to test. Leave the tag field blank for development builds. A manual run builds both channels and retains the packages as artifacts. It cannot run either upload job. For a release candidate, repeat the run on the reviewed commit with the proposed stable tag to catch a version mismatch.
2. Choose an unused stable version. Update the version in this note, `setup.py`, `selective_search/meta.yaml`, both READMEs and the English and Chinese manual together. Keep the Conda build number at zero for a new version. Check that both registries have the expected version available before announcing it.
3. From the checkout root in a disposable Python environment, set `RELEASE_TAG` to the proposed stable tag, or leave it unset for a development build. Start with an empty or absent `dist/` directory.

```sh
python -m pip install build twine
python -m build
python -m twine check --strict dist/*
python -I -m pip install dist/*.whl
python -m pip check
python -I scripts/check_install.py "${RELEASE_TAG:-}"
python -I -m unittest discover -s tests -v
python -I examples/merges.py
```

4. Activate an environment with Miniforge and conda-build. Use the `conda-build` executable in that environment. When the base installation cannot discover plugins in an activated environment, `conda build` can fail even after a successful installation. Stay at the checkout root. Create a temporary build directory outside the checkout and unpack the source distribution built in step 3.

```sh
work=$(mktemp -d "${TMPDIR:-/tmp}/selective-search.XXXXXXXX")
mkdir "$work/source"
tar -xzf dist/*.tar.gz --strip-components=1 -C "$work/source"
conda-build "$work/source/selective_search" --package-format conda --no-anaconda-upload --output-folder "$work/packages"
```

   Conda's package test compares the rendered package version with the installed Python distribution. The recipe installs its wheel by package name so that `pip freeze` records the version instead of a build directory. The source archive includes the recipe. The noarch package omits Conda's rendered copy, which contains local paths. To exercise the local channel and its dependencies before uploading, continue in the same POSIX shell.

```sh
conda create --yes -p "$work/check" --override-channels -c "file://$work/packages" -c conda-forge python=3.12 pip selective_search
conda run -p "$work/check" python -I "$work/source/scripts/check_install.py"
conda run -p "$work/check" python -I -m unittest discover -s "$work/source/tests" -v
```

5. Verify that the GitHub secret `PYPI_PASSWORD` contains a project-scoped PyPI API token for the `__token__` user and `ANACONDA_TOKEN` permits uploading to the ChenjieXu channel. Never put tokens in a commit, release description or issue.

## Publish and recover

Tag the reviewed, green commit on master. Publishing a stable GitHub Release triggers a fresh wheel install and tests on all configured interpreters. Drafts and prereleases do not publish packages. The tag must equal `v` followed by the stable package version. Conda builds from the Python 3.12 job's tested source archive. Both upload jobs wait for the Conda build and tests. Each job downloads the exact artifacts it publishes.

### Continue a release created by automation

Releases created with the repository's `GITHUB_TOKEN` generally do not trigger
another workflow on `release.published`. GitHub allows an explicit
[`repository_dispatch` event](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/trigger-a-workflow).
Use this only after confirming that the stable GitHub Release is public and
no publishing run or upload already exists. The **Run workflow** button
remains a rehearsal and cannot publish.

The repository owner or a trusted workflow running as `github-actions[bot]`
can send the following JSON to
`POST /repos/ChenjieXu/selective_search/dispatches`. Replace the placeholder
with the full lowercase SHA of the reviewed merge on `master`. In a workflow,
the sender needs repository contents write permission to dispatch the event.
The receiving workflow has read-only repository permissions.

```json
{
  "event_type": "publish-stable-distributions",
  "client_payload": {
    "release_tag": "v1.2.0",
    "commit": "<40-character master merge SHA>"
  }
}
```

Keep `master` at this commit until authorization completes. The receiver
checks the actor, default branch, event SHA, checkout, fetched master tip,
peeled tag and public release state. Annotated and lightweight tags are
supported. The run log records the verified tag, SHA and actor. The normal
Python matrix and Conda checks run again before either upload. Both release
routes share one concurrency group per tag. Neither upload skips existing
files or forces replacement.

### Verify and recover

Check [PyPI](https://pypi.org/project/selective-search/), [Anaconda](https://anaconda.org/ChenjieXu/selective_search) and the release, then install each published build in a clean environment and run the isolated checks above from the same checkout.

If an upload fails, check both registries by filename and SHA-256. Recover
one registry at a time. Download the original assets from the public GitHub
Release and verify them against its published digests. Rebuilding the same
tag can change archive timestamps and hashes.

- For PyPI, upload only the missing wheel or source archive (or both).
- For Anaconda, upload only the missing noarch `.conda` file to the ChenjieXu channel.

Use the failed job again only if all its files are absent and its retained
artifacts match the release byte for byte. Otherwise upload the verified
missing originals individually. Stop on any conflicting digest. Never force
an overwrite, skip conflicts or move a public tag. Verify the published
digests and repeat the clean installs. For a defective release, document
the affected versions and prepare a patch release.
