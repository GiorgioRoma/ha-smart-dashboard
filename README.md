# HA Smart Dashboard

![HA Smart Dashboard icon](custom_components/ha_smart_dashboard/brand/icon.png)

**1.0.0-beta.1 — experimental / sperimentale**

Automatic home dashboard for Home Assistant: device discovery, floors, rooms, energy, climate, security and customizable layout. Administrator only. Main panel currently in Italian. No external cloud service. Home Assistant 2025.1 minimum is provisional; runtime compatibility has not been verified.

## HACS installation / Installazione HACS

Add `https://github.com/GiorgioRoma/ha-smart-dashboard` as a custom repository, category Integration. Download the beta (enable pre-releases if necessary), restart Home Assistant, then Settings > Devices & services > Add integration > HA Smart Dashboard. Open Smart Dashboard in the sidebar and follow the wizard.

- [Italiano: installazione e collaudo](docs/install-it.md)
- [English: installation and testing](docs/install-en.md)

Backup before testing. Do not enable controls or energy aggregation until entity mappings have been verified. No changes to Recorder or configuration.yaml are required. HACS and Hassfest validation and actual HA runtime testing are pending.

## License

MIT; see [LICENSE](LICENSE).
