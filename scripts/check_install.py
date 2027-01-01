"""Verify the installed distribution outside the checkout, optionally against a tag."""

import re
import sys
from importlib.metadata import distribution
from pathlib import Path

import numpy as np
import selective_search


def check(tag=""):
    dist = distribution("selective-search")
    module = Path(selective_search.__file__).resolve()
    source = Path(__file__).resolve().parents[1] / "selective_search"
    if module != Path(str(dist.locate_file("selective_search/__init__.py"))).resolve():
        raise SystemExit("Imported module does not match the installed distribution")
    if module.parent == source:
        raise SystemExit("Imported the source checkout instead of the installed package")
    if dist.metadata.get("Requires-Python") != ">=3.8":
        raise SystemExit("Unexpected minimum Python version in the package metadata")
    links = dist.metadata.get_all("Project-URL", [])
    if not any(link.startswith("Documentation, ") for link in links):
        raise SystemExit("Missing documentation URL in the package metadata")
    recipe = source / "meta.yaml"
    lines = recipe.read_text(encoding="utf-8").splitlines()
    if '{% set version = "' + dist.version + '" %}' not in lines or "  version: {{ version }}" not in lines:
        raise SystemExit(f"Conda recipe must use the installed version {dist.version}")
    if tag and (not re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+", tag) or tag != f"v{dist.version}"):
        raise SystemExit(f"Release tag {tag!r} does not match a stable build of {dist.version}")

    image = np.zeros((96, 144, 3), dtype=np.uint8)
    image[16:72, 20:62] = [31, 94, 210]
    boxes = selective_search.selective_search(image, mode="single")
    if (0, 0, 144, 96) not in selective_search.box_filter(boxes):
        raise SystemExit("Missing full-image proposal on the two-colour fixture")
    print(f"Verified selective-search {dist.version} from {module}")


if __name__ == "__main__":
    check(*sys.argv[1:])
