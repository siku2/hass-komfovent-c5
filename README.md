# Komfovent C5 Home Assistant Integration

[![GitHub Release](https://img.shields.io/github/release/siku2/hass-komfovent-c5.svg?style=flat-square)](https://github.com/siku2/hass-komfovent-c5/releases)
[![HACS](https://img.shields.io/badge/HACS-Custom-orange.svg?style=flat-square)](https://hacs.xyz/docs/faq/custom_repositories)

[![License](https://img.shields.io/github/license/siku2/hass-komfovent-c5.svg?style=flat-square)](LICENSE)
[![GitHub Activity](https://img.shields.io/github/commit-activity/y/siku2/hass-komfovent-c5.svg?style=flat-square)](https://github.com/siku2/hass-komfovent-c5/commits/main)

## Installation

Make sure you have [HACS](https://hacs.xyz) installed.

1. Add this repository as a custom repository to HACS: [![Add Repository](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=siku2&repository=hass-komfovent-c5&category=integration)
2. Use HACS to install the integration.
3. Restart Home Assistant.
4. Set up the integration using the UI: [![Add Integration](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=komfovent_c5)

## Contributions are welcome

If you want to contribute to this please read the [Contribution guidelines](CONTRIBUTING.md)

### Providing translations for other languages

[![GitLocalize](https://gitlocalize.com/repo/8933/whole_project/badge.svg)](https://gitlocalize.com/repo/8933)

If you would like to use the integration in another language, you can help out by providing the necessary translations.

[Head over to **GitLocalize** to start translating.](https://gitlocalize.com/repo/8933)

If your desired language isn't available there, just open an issue to request it.

You can also just do the translations manually in [custom_components/komfovent_c5/translations/](./custom_components/komfovent_c5/translations/) and open a pull request with the changes.

For dashboard example you can use [lovelace_dashboard.md](./lovelace_dashboard.md)

For Telegram notifications on active alarms and dirty filters, see the ready-to-use Home Assistant package in [packages/komfovent_c5_telegram_alerts.yaml](./packages/komfovent_c5_telegram_alerts.yaml).
