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
#   update-registry.py --modules-dir <dir with SMCstylus module repos> [--registry <json>] [--exclude-file <txt>] [--check]
#
# Module folders (registration.php + composer.json of type magento2-module) missing from the registry are
# appended: with the full entry from <modules-dir>/MainCore/etc/smcstylus_magento_modules.json when it lists
# them, else built from composer.json (with a warning, the curated fields then need filling by hand).
# Modules that must not be listed publicly are named in an exclusions file kept next to the module folders, outside
# any public repository (default <modules-dir>/registry-exclude.txt; one module name or slug per line, # comments):
# they are removed from the registry when present and never added.
# --check prints the drift (updates, "missing <Module>", "remove <Module>") and exits 1 when the registry is behind,
# without writing anything.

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


def load_excluded(path: Path) -> set:
    """Module names or slugs of the exclusions file; an absent file excludes nothing."""
    if not path.is_file():
        return set()
    lines = (line.split("#", 1)[0].strip() for line in path.read_text(encoding="utf-8").splitlines())
    return {line for line in lines if line}


def is_excluded(entry: dict, excluded: set) -> bool:
    return entry.get("module") in excluded or entry.get("slug") in excluded


def new_modules(modules_dir: Path, known: set) -> list:
    """Module folders in `modules_dir` that are not in the registry yet, as (module, composer dict)."""
    found = []
    for folder in sorted(p for p in modules_dir.iterdir() if p.is_dir()):
        module = f"SMCstylus_{folder.name}"
        if module in known or not (folder / "registration.php").is_file() or not (folder / "composer.json").is_file():
            continue
        composer = json.loads((folder / "composer.json").read_text(encoding="utf-8"))
        if composer.get("type") == "magento2-module":
            found.append((module, composer))
    return found


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--modules-dir", required=True, type=Path, help="directory holding one folder per SMCstylus module")
    ap.add_argument("--registry", type=Path, default=Path(__file__).resolve().parent.parent / "magento2" / "smcstylus_magento_modules.json")
    ap.add_argument("--exclude-file", type=Path, help="modules never listed (default <modules-dir>/registry-exclude.txt)")
    ap.add_argument("--check", action="store_true", help="report drift only, exit 1 when the registry is behind")
    args = ap.parse_args()
    excluded = load_excluded(args.exclude_file or args.modules_dir / "registry-exclude.txt")

    registry = json.loads(args.registry.read_text(encoding="utf-8"))
    if not isinstance(registry, list):
        print("registry must be a JSON list", file=sys.stderr)
        return 2

    drift = 0
    for entry in [e for e in registry if is_excluded(e, excluded)]:
        drift += 1
        print(f"remove {entry.get('module')}: excluded")
        registry.remove(entry)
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

    source = {}
    maincore = args.modules_dir / "MainCore" / "etc" / "smcstylus_magento_modules.json"
    if maincore.is_file():
        source = {e.get("module"): e for e in json.loads(maincore.read_text(encoding="utf-8"))}
    for module, composer in new_modules(args.modules_dir, {e.get("module") for e in registry} | excluded):
        if source.get(module, {}).get("slug") in excluded:
            continue
        drift += 1
        print(f"missing {module}")
        if args.check:
            continue
        if module in source:
            registry.append(source[module])
        else:
            print(f"warning {module}: not in MainCore's registry, entry built from composer.json only (fill slug, title, license, icon, description by hand)", file=sys.stderr)
            registry.append({"vendor": "SMCstylus", "module": module, **composer_entry(composer)})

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
    # a module folder missing from the registry is reported
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        for name, typ in (("A", "magento2-module"), ("B", "library")):
            (Path(d) / name).mkdir()
            (Path(d) / name / "registration.php").write_text("<?php")
            (Path(d) / name / "composer.json").write_text(json.dumps({"type": typ, "version": "1.0.0"}))
        assert [m for m, _ in new_modules(Path(d), {"SMCstylus_X"})] == ["SMCstylus_A"]
        assert new_modules(Path(d), {"SMCstylus_A"}) == []
        # the exclusions file: module names or slugs, comments and blank lines ignored
        (Path(d) / "x.txt").write_text("# private\nSMCstylus_A\n\nsecret-slug  # by slug\n")
        excluded = load_excluded(Path(d) / "x.txt")
        assert excluded == {"SMCstylus_A", "secret-slug"} and load_excluded(Path(d) / "none.txt") == set()
        assert is_excluded({"module": "SMCstylus_A"}, excluded) and is_excluded({"module": "SMCstylus_B", "slug": "secret-slug"}, excluded)
        assert not is_excluded({"module": "SMCstylus_X", "slug": "x"}, excluded)
        assert new_modules(Path(d), {"SMCstylus_X"} | excluded) == []  # an excluded folder is never added


if __name__ == "__main__":
    _selfcheck()
    sys.exit(main())
