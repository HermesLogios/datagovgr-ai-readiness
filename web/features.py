"""Switches of the public site, read from web/features.json.

The file is the one place where a part of the site is turned on or off. The build of the pages
(web/build.py), the local preview (web/preview.py) and the Worker of the site (web/worker.js) read it.

    second_opinion   true: the second opinion of a model on the description of a dataset is offered;
                     false: no page names it, and its two relays answer 404
"""

import json
from pathlib import Path

FEATURES_FILE = Path(__file__).resolve().parent / "features.json"
SWITCHES = ("second_opinion",)


def load_features(path: Path = FEATURES_FILE) -> dict[str, bool]:
    """The switches of the file, each true or false.

    A file that cannot be read, a switch that is missing or unknown, and a value other than true or false raise
    ValueError, so that a mistake in the file stops the build instead of choosing a position.
    """
    try:
        values = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise ValueError(f"{path.name} cannot be read as JSON: {error}") from error
    if not isinstance(values, dict):
        raise ValueError(f"{path.name} must hold an object with the switches {', '.join(SWITCHES)}")
    unknown = sorted(set(values) - set(SWITCHES))
    missing = [name for name in SWITCHES if name not in values]
    if unknown or missing:
        raise ValueError(f"{path.name}: unknown switches {unknown or 'none'}, missing switches {missing or 'none'}")
    wrong = [name for name in SWITCHES if not isinstance(values[name], bool)]
    if wrong:
        raise ValueError(f"{path.name}: {', '.join(wrong)} must be true or false")
    return {name: values[name] for name in SWITCHES}
