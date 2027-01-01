# Contributing

For an installation failure, include the command, OS, Python version, source commit or package version, and `python -m pip freeze` with private URLs removed. For proposal changes, include the input shape and dtype, mode, filters, and a synthetic image that reproduces the issue. Report sensitive issues [privately](SECURITY.md).

Run the following in a clean Python 3.12 environment from the checkout.

```sh
python -m pip install .
python -m pip check
python -I scripts/check_install.py
python -I -m unittest discover -s tests -v
```

The isolated checks import the installed package. Reinstall after editing or omit `-I` on the unittest command to test the working tree. Add a regression for each bug. For performance changes compare the complete ordered proposal list with `random_sort=False`, record image sizes, and measure warm and cold runs separately.

For manual edits, install `docs/requirements.txt` in a separate environment and run `mkdocs build --strict`. Run `python examples/merges.py` and move `merges.html` into the generated `site/` to preview the interactive example. Check the [release notes and packaging steps](RELEASING.md) before changing versions or publishing.
