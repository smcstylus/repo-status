# Changelog

All notable changes to this project are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Added
- Add Google Tag Manager 1.0.0 with consent integration, ecommerce events and queued server delivery.

## [1.0.0] - 2026-10-25

### Added
- `magento2/smcstylus_magento_modules.json`: the registry of the 17 SMCstylus Magento 2 modules, moved
  here from the Main Core repository so a module release no longer needs a Main Core release.
- `assets.icon_class` on every entry (Remix Icon class shown in the admin).
- `scripts/update-registry.py`: syncs version, release date, requirements and links from each module's
  `composer.json`; `--check` reports drift.
