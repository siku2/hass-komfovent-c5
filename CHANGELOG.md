# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.5.0] - 2026-12-01

### Added
- **Filter Impurity Sensors (`sensor`):** Exposed `OutdoorAirFilterImpurity` (Modbus reg. `2207`) and `ExtractAirFilterImpurity` (Modbus reg. `2208`) respecting the `OUTDOOR_FILTER` / `EXTRACT_FILTER` availability flags in register `2200`.
- **Digital Filter Status (`binary_sensor`):** Added `OutdoorAirFilterDirty` and `ExtractAirFilterDirty` (`device_class: problem`) combining Modbus digital inputs (`2852`/`2853`) and active filter alarms (`CHANGE_OUTDOOR_AIR_FILTER` / `CHANGE_EXTRACT_AIR_FILTER`).
- **Lovelace SVG Card (`komfovent-card.js`):**
  - Added animated SVG dashboard card and documentation (`lovelace_dashboard.md`).
  - Added optional `filter_outdoor` and `filter_extract` configuration parameters supporting both `%` impurity sensors and `binary_sensor` clean/dirty entities with color thresholds (`<60%` green, `60–79%` orange, `≥80%` or dirty red with alert indicator).
- **Telegram Alerts Package:** Added ready-to-use Home Assistant package (`packages/komfovent_c5_telegram_alerts.yaml`) for Telegram notifications on active/cleared AHU alarms and dirty filters (both `%` threshold and binary status).
- **Italian Localization:** Added Italian (`it.json`) translations and C5 `ITALIAN` language setting, plus updated `en.json` and `de.json` with filter entity translations.
- **Unit Tests:** Added unit tests for filter Modbus parsing and digital filter input reading (`tests/komfovent_c5/api/test_filters.py`).
