"""Copy the gtw08-modbus device library into the integration.

    python scripts/vendor.py --library ../gtw08-modbus

The library becomes the subpackage custom_components/gtw08/gtw08_modbus, and
the integration imports it relatively. Its one requirement, modbus-connection,
comes with Home Assistant's modbus integration.
"""

import argparse
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parent.parent
TARGET = ROOT / "custom_components" / "gtw08" / "gtw08_modbus"


def main() -> None:
    """Replace the vendored library with the one from a checkout."""
    parser = argparse.ArgumentParser(description="Vendor the gtw08-modbus library.")
    parser.add_argument("--library", type=Path, default=ROOT.parent / "gtw08-modbus")
    args = parser.parse_args()

    # Copy next to the target first, so a wrong --library keeps the old copy
    staging = TARGET.with_name(f"{TARGET.name}.new")
    shutil.rmtree(staging, ignore_errors=True)
    shutil.copytree(
        args.library / "src" / "gtw08_modbus",
        staging,
        ignore=shutil.ignore_patterns("__pycache__"),
    )
    shutil.rmtree(TARGET, ignore_errors=True)
    staging.rename(TARGET)


if __name__ == "__main__":
    main()
