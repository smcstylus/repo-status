#!/usr/bin/env python3
# repo-status – sync the Magento module registry from the modules' composer.json files.
#
# @author    Mihai Calin Simion <simion.mihai.calin@gmail.com> | https://smcstylus.com
# @copyright Copyright (c) 2026 Mihai Calin Simion
# @license   MIT, see the LICENSE file
# @link      https://github.com/smcstylus/repo-status
#
# Only the fields a release changes are synced (version, release_date, magento, php, requires, urls);
# the curated fields (title, slug, description, assets, security) are left as they are in the registry.
#
#   update-registry.py --modules-dir <dir with SMCstylus module repos> [--registry <json>] [--check]
#
# --check prints the drift and exits 1 when the registry is behind, without writing anything.

import argparse
import json
import sys
from pathlib import Path

SYNCED = ("version", "release_date", "magento", "php", "requires", "urls")


def composer_entry(composer: dict) -> dict:
    smc = composer.get("extra", {}).get("smcstylus", {})
    entry = {"version": composer.get("version")}
    for key in ("release_date", "php", "requires"):
        if key in smc:
            entry[key] = smc[key]
    if "magento" in smc:
        entry["magento"] = dict(smc["magento"])
    # only the three links the registry schema knows; a module may list others (product, support)
    urls = {k: v for k, v in smc.get("urls", {}).items() if k in ("repository", "docs", "changelog")}
    if urls:
        entry["urls"] = urls
    return entry


def merge(registry_entry: dict, fresh: dict) -> list:
    """Apply the synced fields of `fresh` onto `registry_entry`; return the list of changed field names."""
    changed = []
    for key in SYNCED:
        if key not in fresh or fresh[key] is None:
            continue
        if key in ("magento", "urls"):
            # merge: keep curated keys (magento.edition, links the module does not declare), sync the rest
            merged = dict(registry_entry.get(key, {}))
            merged.update(fresh[key])
            if merged != registry_entry.get(key):
                registry_entry[key] = merged
                changed.append(key)
            continue
        if registry_entry.get(key) != fresh[key]:
            registry_entry[key] = fresh[key]
            changed.append(key)
    return changed


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--modules-dir", required=True, type=Path, help="directory holding one folder per SMCstylus module")
    ap.add_argument("--registry", type=Path, default=Path(__file__).resolve().parent.parent / "magento2" / "smcstylus_magento_modules.json")
    ap.add_argument("--check", action="store_true", help="report drift only, exit 1 when the registry is behind")
    args = ap.parse_args()

    registry = json.loads(args.registry.read_text(encoding="utf-8"))
    if not isinstance(registry, list):
        print("registry must be a JSON list", file=sys.stderr)
        return 2

    drift = 0
    for entry in registry:
        module = entry.get("module", "")
        folder = args.modules_dir / module.split("_", 1)[-1]
        composer_file = folder / "composer.json"
        if not composer_file.is_file():
            print(f"skip   {module}: no {composer_file}")
            continue
        composer = json.loads(composer_file.read_text(encoding="utf-8"))
        changed = merge(entry, composer_entry(composer))
        if changed:
            drift += 1
            print(f"update {module}: {', '.join(changed)} -> {entry['version']} ({entry.get('release_date')})")

    if args.check:
        print(f"{drift} entr{'y' if drift == 1 else 'ies'} behind" if drift else "registry up to date")
        return 1 if drift else 0

    if drift:
        args.registry.write_text(json.dumps(registry, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{drift} entr{'y' if drift == 1 else 'ies'} updated" if drift else "registry up to date")
    return 0


def _selfcheck() -> None:
    entry = {"module": "SMCstylus_X", "version": "1.0.0", "magento": {"min": "2.4.5", "edition": ["CE"]}, "title": "X"}
    fresh = composer_entry({"version": "1.1.0", "extra": {"smcstylus": {"release_date": "2026-01-02", "magento": {"min": "2.4.6", "maxTested": "2.4.6-p15"}}}})
    assert merge(entry, fresh) == ["version", "release_date", "magento"]
    assert entry["magento"] == {"min": "2.4.6", "maxTested": "2.4.6-p15", "edition": ["CE"]}  # edition kept
    assert entry["title"] == "X" and merge(entry, fresh) == []  # idempotent, curated fields untouched


if __name__ == "__main__":
    _selfcheck()
    sys.exit(main())
