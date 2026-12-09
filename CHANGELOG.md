# Changelog

All notable changes to this project are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [1.0.1] - 2026-12-09

### Added
- `scripts/update-registry.py`: an exclusions file (`registry-exclude.txt` in the modules directory, or
  `--exclude-file`) for the modules that are never listed; they are removed when present and never added.

### Changed
- Author identity and contact details (name Mihai-Călin SIMION, smcstylus@gmail.com, www.smcstylus.com); single author.
- Register the identity patch releases of the 45 public Magento modules and Main Core 1.32.1 (version and release date).
- A module that is not public is no longer listed.
- Register Product Search 1.2.0.
- Register SEO Lite 1.11.0 and Product Shortcodes 1.4.0.
- Register Google Tag Manager 1.5.0.
- Register Product Shortcodes 1.3.0.

### Changed
- Register Contact Subjects 1.0.1 and RMA 1.3.0 for the customer account release.

### Changed
- README on the shared SMCstylus model: GeoIP Redirect 1.0.2, Google Captcha 1.0.2, Google Tag Manager 1.0.3.
- Main Core 1.11.0 (alphabetical, grouped SMCstylus configuration tab); configuration labels without the "SMCstylus" prefix: Blog on Steroids 3.50.8, Company Name Normalizer 1.1.7, CSP Manager 1.0.1, Google Captcha 1.0.1, Google Tag Manager 1.0.2, Guest VAT Checkout 1.2.7, Mega Menu 1.0.1, Postcode Normalizer 1.0.5, WebP 1.0.5.
- GeoIP Redirect and Google Tag Manager 1.0.1 declare installed-module icons in Composer metadata.
- WebP 1.0.1: the custom cwebp binary is read only from env.php; encoder setting and server status.
- Main Core 1.10.1: installed modules declare their own icon in composer.json.
- WebP 1.0.2: distinct admin icon `ri-image-line`.
- WebP 1.0.3: the module provides the gallery view model argument, so a theme works without it.
- WebP 1.0.4: WebP keys in configurable and swatch image JSON; `convert --path --limit` queues at most N files.

### Added
- Gallery 1.0.0 with localized album URLs, secure media uploads, CMS widgets and cache-friendly rendering.
- Gallery 1.1.0 (admin grids, one form for all Store Views, multiple upload) and Main Core 1.30.4 (styled file inputs on SMCstylus pages).
- Main Core 1.30.5: module tabs and page buttons on one row.
- Cron Manager 1.1.2: Jobs page in the card style of the other pages.
- Admin tab bar (Main Core 1.30.5 or later): Product Add-ons 1.1.0, Product Attachments 1.5.0, Product Icons 1.1.0, Product Feed 1.5.0, Reviews 1.1.0, Newsletter Coupon 1.7.0, CSP Manager 1.3.0, Cron Manager 1.2.0.
- RMA 1.2.1: storefront URLs in the language of each store view (1.2.0) and the admin tab bar; requires Main Core 1.30.5.
- Google Captcha 1.0.0 with robot icon, compatibility metadata and documentation links.
- Add Google Tag Manager 1.0.0 with consent integration, ecommerce events and queued server delivery.
- GeoIP Redirect 1.0.0: independent MaxMind country redirects, MMDB updates and aggregate statistics, with a Remix earth icon.
- WebP 1.0.0: WebP twins for media images served through `<picture>`, converted out of band by cron (system or pinned cwebp, GD fallback).

### Changed
- Main Core 1.10.0: shared media path guard, WebP converter, process runner, managed binary and bounded job services.

## [1.0.0] - 2026-10-25

### Added
- `magento2/smcstylus_magento_modules.json`: the registry of the 17 SMCstylus Magento 2 modules, moved
  here from the Main Core repository so a module release no longer needs a Main Core release.
- `assets.icon_class` on every entry (Remix Icon class shown in the admin).
- `scripts/update-registry.py`: syncs version, release date, requirements and links from each module's
  `composer.json`; `--check` reports drift.
