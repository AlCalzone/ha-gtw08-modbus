# Contributing

Bug reports, fixes and new features are welcome. Open an [issue](../../issues/new/choose) first for anything bigger than a small fix.

The integration lives in `custom_components/gtw08` and its tests in `tests/gtw08`. The device library in `custom_components/gtw08/gtw08_modbus` is a copy of [gtw08-modbus](https://github.com/AlCalzone/gtw08-modbus). Fix register handling there, then copy it in again:

```bash
python3 scripts/vendor.py --library ../gtw08-modbus
```

Changes are held to the review standard of Home Assistant core. Read [docs/review-checklist.md](docs/review-checklist.md) before you open a pull request, and update `custom_components/gtw08/quality_scale.yaml` when a change completes a rule. Mark a rule `done` only once the code and the tests fully cover it.

## Setup

You need Python 3.14. Create a virtual environment and install the requirements:

```bash
python3.14 -m venv .venv
source .venv/bin/activate
scripts/setup
```

The dev container in `.devcontainer.json` runs `scripts/setup` for you.

## Run the tests

```bash
python3 -m pytest --cov=custom_components.gtw08 --cov-report=term-missing --cov-fail-under=100
```

CI requires 100 % coverage of the integration. The vendored library is left out, because its own repository tests it. CI runs the tests twice:

- against the minimum Home Assistant version in `hacs.json`, with `requirements_test_min.txt`;
- against the latest release, with `requirements_test.txt`.

To try the minimum version locally, install `requirements_test_min.txt` into a second virtual environment.

After a change to an entity or a device, update the snapshots and review the diff:

```bash
python3 -m pytest --snapshot-update
```

## Lint

```bash
scripts/lint
```

It formats and fixes the code with ruff, then runs:

- `mypy custom_components scripts` in strict mode;
- `scripts/check_quality_scale.py`, which checks `quality_scale.yaml` against the rules of Home Assistant's quality scale.

There is no `strings.json`. Edit `translations/en.json` directly and write every string in full, because custom integrations can't use `[%key:...%]` references.

## Run Home Assistant

```bash
scripts/develop
```

It starts Home Assistant on port 8123 with a configuration in `config/` and the integration loaded from this repository.

## Pull requests

Keep one feature per pull request, and put a dependency bump in its own pull request. CI runs hassfest, the HACS validation, the tests, ruff, mypy and the quality scale check. All of them have to pass.

Label each pull request, because the release notes group pull requests by label (see `.github/release.yml`):

- `enhancement` for features;
- `bug` for fixes;
- `documentation` for docs-only changes.

## Release

Release tags have the form `X.Y.Z` with no `v` prefix, for example `1.0.0`.

1. Open a pull request that sets `version` in `custom_components/gtw08/manifest.json` to the new version, and merge it once CI passes.
2. On GitHub, draft a new release from `main`. Create the tag `X.Y.Z` in the release form.
3. Click "Generate release notes" and edit the result if needed.
4. Publish the release. A tag alone isn't enough, because the Marketplace only offers published releases.

Publishing runs `.github/workflows/release.yml`. It fails if the tag doesn't match `version` in `manifest.json`, then runs the same checks as CI on the tagged commit. The workflow doesn't change the release. If it fails, delete the release and the tag, fix the cause and release again.

## License

By contributing, you agree that your contributions are licensed under the [Apache License 2.0](LICENSE).
