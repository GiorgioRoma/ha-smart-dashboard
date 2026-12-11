# HACS installation (after publication)
1. Back up HA and preferably use a test instance.
2. Open HACS custom repositories, add the verified public repository URL and choose Integration.
3. Download 1.0.0-beta.1 (enable pre-releases if necessary).
4. Restart HA. Settings > Devices & services > Add integration > HA Smart Dashboard.
5. Open Smart Dashboard in the sidebar as administrator and follow the wizard.
6. Verify inventory, floors, rooms and energy sources before enabling controls or aggregation.

Before updating export your settings JSON, download the HACS update and restart. To uninstall, delete the integration entry, remove the HACS download and restart. Settings are intentionally retained. Do not edit .storage. Check Settings > System > Logs for errors. The panel is currently Italian and admin-only; runtime compatibility remains unverified.
