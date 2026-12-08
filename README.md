<div align="center">

# repo-status

**The machine-readable registry of SMCstylus releases, read by the SMCstylus modules themselves.**

[![Format](https://img.shields.io/badge/format-JSON-2ea44f)](#format)
[![License: MIT](https://img.shields.io/badge/License-MIT-2ea44f)](LICENSE)

[What it is](#what-it-is) · [Files](#files) · [Format](#format) · [How clients read it](#how-clients-read-it) · [Updating](#updating)

</div>

---

## What it is

One small repository that holds the list of SMCstylus modules and their current versions, so that the
software which shows that list (today: the **SMCstylus Modules** and **About** pages of
[SMCstylus Main Core](https://github.com/smcstylus/magento2-main-core) for Magento 2) does not need a new
release of its own every time another module is released.

The data is informational: versions, release dates, requirements, links, an icon. Nothing is installed or
executed from it.

## Files

| Path | Consumed by |
|---|---|
| `magento2/smcstylus_magento_modules.json` | SMCstylus Main Core 1.9.0 and later (`SMCstylus\MainCore\Model\PluginFeed`) |

Raw URL of the Magento registry:
`https://raw.githubusercontent.com/smcstylus/repo-status/main/magento2/smcstylus_magento_modules.json`

## Format

`magento2/smcstylus_magento_modules.json` is a JSON **list**; one object per module:

```json
{
  "vendor": "SMCstylus",
  "module": "SMCstylus_CspManager",
  "slug": "csp-manager",
  "title": "CSP Manager",
  "version": "1.0.0",
  "license": "MIT",
  "release_date": "2026-10-20",
  "magento": { "min": "2.4.6", "maxTested": "2.4.6-p15", "edition": ["CE", "EE"] },
  "php": { "min": "8.1", "maxTested": "8.5" },
  "requires": ["SMCstylus_MainCore>=1.8.4"],
  "urls": {
    "repository": "https://github.com/smcstylus/magento2-csp-manager",
    "docs": "https://github.com/smcstylus/magento2-csp-manager#readme",
    "changelog": "https://github.com/smcstylus/magento2-csp-manager/blob/main/CHANGELOG.md"
  },
  "assets": {
    "icon_svg": "https://raw.githubusercontent.com/smcstylus/magento2-main-core/main/view/adminhtml/web/images/smcstylus-m2-tools.svg",
    "icon_class": "ri-shield-keyhole-line"
  },
  "security": { "checksum_sha256": null, "pgp_signature": null },
  "description": "One sentence, no client names."
}
```

- `slug` is the public repository name without the `magento2-` prefix.
- `assets.icon_class` is a [Remix Icon](https://remixicon.com/) class shown next to the module in the admin;
  clients fall back to a default icon when it is missing.
- Fields are only ever added, never renamed or removed, so older clients keep working.

## How clients read it

Main Core 1.9.0 reads the registry in this order and stops at the first that works:

1. its local copy when it is less than 15 minutes old (`var/smcstylus/maincore/plugin_feed.json`),
2. this repository (raw URL above), then the mirror on smcstylus.com,
3. the local copy whatever its age (offline, firewall, GitHub outage),
4. the snapshot bundled with the Main Core release.

The local copy is written at `setup:upgrade` and refreshed by a cron job (daily, weekly, or off — a Main
Core setting), so an installation that never reaches GitHub still shows the newest list it ever saw.

## Updating

A release of a module changes `version`, `release_date`, `magento`, `php`, `requires` and `urls`; all of
these are declared in the module's own `composer.json` (`version` and `extra.smcstylus.*`). The script syncs
them into the registry and leaves the curated fields (title, description, icon) alone:

```bash
scripts/update-registry.py --modules-dir /path/to/SMCstylus/modules --check   # report drift, exit 1 if behind
scripts/update-registry.py --modules-dir /path/to/SMCstylus/modules           # write the registry
```

A module folder missing from the registry is added, with its entry from Main Core's registry when it is there.
Modules that must not be listed publicly go in an exclusions file next to the module folders, outside any
public repository: `registry-exclude.txt` in the modules directory (or `--exclude-file <path>`), one module name
(`SMCstylus_Example`) or slug per line, `#` for comments. They are removed from the registry when present and
never added.

## Links

- Repository: <https://github.com/smcstylus/repo-status>
- Changelog: [CHANGELOG.md](CHANGELOG.md)
- Issues: <https://github.com/smcstylus/repo-status/issues>

## License

MIT. See [LICENSE](LICENSE).

© Mihai Calin Simion · [simion.mihai.calin@gmail.com](mailto:simion.mihai.calin@gmail.com) · [smcstylus.com](https://smcstylus.com) · [github.com/smcstylus](https://github.com/smcstylus)
