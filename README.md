<!-- readme:header-start -->
<!-- ha-marketplace:exclude-start -->
<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=03a9f4&height=200&section=header&text=Pepper&fontSize=44&fontColor=ffffff&fontAlignY=40&desc=An%20unofficial%20Home%20Assistant%20integration%20for%20Pepper%20deal%20sharing%20platforms%20%28MyDealz%2C%20Ho...&descAlignY=68&descSize=18" alt="Pepper Banner" width="100%">
</p>
<!-- ha-marketplace:exclude-end -->

# Pepper

<!-- ha-marketplace:exclude-start -->
[![CI](https://github.com/FaserF/ha-pepper/actions/workflows/ci.yml/badge.svg)](https://github.com/FaserF/ha-pepper/actions/workflows/ci.yml)
[![Downloads (Current release)](https://img.shields.io/github/downloads/FaserF/ha-pepper/latest/pepper.zip?label=Downloads%20(Current%20release)&style=flat-square)](https://github.com/FaserF/ha-pepper/releases)
[![GitHub Release](https://img.shields.io/github/v/release/FaserF/ha-pepper?style=flat-square)](https://github.com/FaserF/ha-pepper/releases)
[![License](https://img.shields.io/github/license/FaserF/ha-pepper.svg?style=flat-square)](LICENSE)
[![Home Assistant Marketplace (fka HACS)](https://img.shields.io/badge/HA-Marketplace-blue.svg?style=flat-square)](https://my.home-assistant.io/redirect/marketplace_repository/?repository=FaserF/ha-pepper&category=integration)
[![Add to Home Assistant](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=pepper)
[![Documentation](https://img.shields.io/badge/docs-Astro_Starlight-blue.svg?style=flat-square)](https://faserf.github.io/ha-pepper/)
<!-- ha-marketplace:exclude-end -->

An unofficial Home Assistant integration for Pepper deal sharing platforms (MyDealz, HotUKDeals, Chollometro, Dealabs, and more) utilizing the private internal GraphQL API. Track top deals, monitor custom keywords, and configure temperature alerts natively on your dashboard.

## 🧭 Quick Links

| | | | |
| :--- | :--- | :--- | :--- |
| [📖 Docs](https://faserf.github.io/ha-pepper/) | [✨ Features](#-features) | [📦 Installation](#-installation) | [🐛 Issues](https://github.com/FaserF/ha-pepper/issues) |
| [🏠 All HA Projects](https://fabiseitz.de/ha) | [🤝 Contributing](#-contributing) | [❤️ Support](#-support-this-project) | [📄 License](#-license) |
<!-- readme:header-end -->

<!-- readme:docs-start -->
## 📖 Website, Live Demo & Documentation

> Explore the website & interactive documentation at **[https://faserf.github.io/ha-pepper/](https://faserf.github.io/ha-pepper/)** — featuring full-text search, dark/light mode, configuration guides, and FAQ.

[📦 Installation](https://faserf.github.io/ha-pepper/installation/) · [⚙️ Configuration](https://faserf.github.io/ha-pepper/configuration/) · [🛡️ Security](https://faserf.github.io/ha-pepper/security/) · [📄 Pepper Api](https://faserf.github.io/ha-pepper/pepper_api/) · [📄 Support](https://faserf.github.io/ha-pepper/support/)
<!-- readme:docs-end -->

<!-- readme:auto-start -->

## 🏗️ Architecture Overview

An unofficial Home Assistant integration for Pepper deal sharing platforms (MyDealz, HotUKDeals, Chollometro, Dealabs, and more) utilizing the private internal GraphQL API. Track top deals, monitor custom keywords, and configure temperature alerts natively on your dashboard. (`v1.0.4-dev0`)

- **Type:** `ha-integration`
- **Repository:** `https://github.com/FaserF/ha-pepper`
- **HA Domain:** `pepper` (`cloud_polling`)
- **Detected CLI Flags:** 3 option(s)

## 📋 Prerequisites

- Home Assistant `2024.12.0+`
- HACS / Home Assistant Marketplace (recommended) or manual copy

## 🚀 Quickstart

1. Install via **Home Assistant Marketplace (fka HACS)** or copy `custom_components/pepper` into your HA `/config/custom_components/`.
2. Restart Home Assistant.
3. Go to **Settings → Devices & Services → Add Integration** and select **Pepper**.

## ⚙️ Configuration

| Key | Scope | Type | Description |
| :--- | :--- | :--- | :--- |
| `platform` | `config:user` | `string/auto` | Pepper Platform Site |
| `sort_mode` | `config:user, options:init` | `string/auto` | Deals Sort Mode |
| `scan_interval` | `config:user, options:init` | `string/auto` | Update Interval (minutes) |
| `keywords` | `config:user, options:init` | `string/auto` | Tracked Keywords (comma-separated) |
| `groups` | `config:user, options:init` | `string/auto` | Deal Groups (comma-separated) |
| `temp_threshold` | `config:user, options:init` | `string/auto` | Temperature Threshold for Alerts |
| `limit` | `config:user, options:init` | `string/auto` | Max Deals to Fetch |
| `username` | `config:user, config:reauth_confirm, options:init` | `string/auto` | Username (Optional) |
| `password` | `config:user, config:reauth_confirm, options:init` | `string/auto` | Password (Optional) |
| `filter_min_temp` | `config:user, options:init` | `string/auto` | Smart Filter: Minimum Temperature |
| `filter_max_price` | `config:user, options:init` | `string/auto` | Smart Filter: Maximum Price |
| `filter_merchants` | `config:user, options:init` | `string/auto` | Smart Filter: Merchants (comma-separated) |
| `filter_keywords` | `config:user, options:init` | `string/auto` | Smart Filter: Keywords (comma-separated) |
| `privacy_accepted` | `config:privacy` | `string/auto` | I understand and accept this data processing |
| `sentinel_issues_opt_in` | `config:privacy` | `string/auto` | Optional: Share redacted error & diagnostic reports via HA Sentinel |
| `sentinel_analytics_opt_in` | `config:privacy` | `string/auto` | Optional: Share anonymous usage counters via HA Sentinel |

## 🔌 Services & Endpoints

**Home Assistant Services:** `pepper.refresh`, `pepper.search`, `pepper.set_search_query`

## 🔗 Automatic FaserF Ecosystem Connectors

| Connector | Protocol | Integration |
| :--- | :--- | :--- |
| **Home Assistant Supervisor / Core** | `native` | Standardized `faserf-ha-templates` / `faserf-addon-sdk` lifecycle & repairs |

## 🛠️ Troubleshooting

- `cannot_connect`: Failed to connect to the selected Pepper platform. Check your internet connection or try again.
- `invalid_auth`: Invalid username or password.
- `invalid_url`: Invalid URL format.
- `no_results`: No matching results found. Please adjust your search.
- `privacy_required`: Please confirm the data processing notice to continue.
- `timeout`: Connection timed out. Please try again.
- `unknown`: Unexpected error occurred.

<!-- readme:auto-end -->

<!-- readme:install-start -->
<!-- ha-marketplace:exclude-start -->
## 📦 Installation

### Home Assistant Marketplace (fka HACS) (Recommended)

1. Open **Home Assistant Marketplace** (or **HACS**) in Home Assistant.
2. Search for **ha-pepper** (or add `https://github.com/FaserF/ha-pepper` as a custom repository).
3. Download the integration and restart Home Assistant.
4. Add the integration via **Settings → Devices & Services → Add Integration** (`pepper`).

> 💡 **Browse all FaserF Home Assistant integrations & add-ons:** [https://fabiseitz.de/ha](https://fabiseitz.de/ha)

<!-- ha-marketplace:exclude-end -->
<!-- readme:install-end -->

<!-- readme:support-start -->
## ❤️ Support This Project

> I maintain this project in my **free time** — bug hunting, new features, and testing on real hardware. Every donation helps keep open-source projects independent and 100% free.

<div align="center">

[![GitHub Sponsors](https://img.shields.io/badge/Sponsor%20on-GitHub-%23EA4AAA?style=for-the-badge&logo=github-sponsors&logoColor=white)](https://github.com/sponsors/FaserF)&nbsp;&nbsp;
[![PayPal](https://img.shields.io/badge/Donate%20via-PayPal-%2300457C?style=for-the-badge&logo=paypal&logoColor=white)](https://paypal.me/FaserF)

</div>

More sponsorship options: [https://github.com/sponsors/FaserF](https://github.com/sponsors/FaserF)
<!-- readme:support-end -->

<!-- readme:footer-start -->
## 🤖 Autonomous Agent Commands

Interact with `faserf-hermes-agent[bot]` in issues and pull requests:

- `@faserf-hermes-agent review` — Request an on-demand automated code review.
- `@faserf-hermes-agent resolve` — Request autonomous investigation and bugfix PR generation.
- `@faserf-hermes-agent help` — Display supported commands and capabilities.

## 🤝 Contributing

Contributions, issues, and feature requests are welcome via the [issues page](https://github.com/FaserF/ha-pepper/issues).

## 📄 License

Distributed under the [MIT License](LICENSE).
<!-- readme:footer-end -->
