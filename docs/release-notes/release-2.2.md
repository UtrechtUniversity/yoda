---
parent: Release Notes
title: v2.2
nav_order: 85
---
# Release Notes - Yoda v2.2

Version: 2.2

Released: TBA

## What's new

### Changes affecting functionality for data stewards and researchers
-

### Changes affecting technical administrators
- **Landing page customization**: improved configuration options for landing page customization
- **Default delay times**: in Yoda v2.2.0, the default delay times of the asynchronous checksum calculation,
  replication, and revision creation jobs have been changed from 0 to 1 hour. This reduces the risk
  of issues due to asynchronous jobs starting to process data objects that are still being uploaded/changed.
  If you want to set a different delay time, please use the `async_checksum_delay_time`,
  `async_replication_delay_time` and/or `async_revision_delay_time` parameters to customize this.
- **iRODS protected paths**: in Yoda v2.2.0, iRODS has been upgraded to v5.1.0. And iRODS 5.1 no longer
  stores data in the following directories: `/etc/irods`, `/var/lib/irods` (except `/var/lib/irods/Vault/`), `/var/run/irods` and the iRODS plugin directory, as they are protected
  (see the [iRODS 5.1.0 release notes](https://docs.irods.org/5.1.0/release_notes/)).
  Uploading data objects to a resource whose path is protected will fail. Hence, check your resource vault paths before upgrading. One way to check that no data objects use the protected path; this should return `CAT_NO_ROWS_FOUND` is that:
   ```bash
   iquest "%s" "select DATA_PATH where DATA_PATH like '/var/lib/irods/%' and DATA_PATH not like '/var/lib/irods/Vault/%'"
   ```

- **Development environments**: the vaults of the development environments have moved from
  `/var/lib/irods` to `/data`. So a fresh deployment is needed; the default allinone environment with NFS enabled is not affected.

- **Checksums of portal uploads**: the portal now has iRODS compute the checksum of an uploaded file when
  the last chunk is closed, so uploads have a checksum as soon as they are complete. Use the
  `yoda_portal_upload_checksum_on_close` parameter to switch this off.

### Other changes
- iRODS: upgrade to v5.1.0
- GoCommands: update to v0.12.5
- Mailpit: update to v1.35.0
- Bad bots list: update to v2.3

### Known issues
- Deadlock in msiDataObjRepl & msiDataObjCopy when called from Python ([irods/irods_rule_engine_plugin_python#54](https://github.com/irods/irods_rule_engine_plugin_python/issues/54))

## Upgrading from previous release

### Software version requirements

The playbook requires Ansible 2.16.x or higher.

Version constraints:
- Requires Yoda external user service to be on version 2.1.x or higher.
- Requires Yoda public server to be on version 2.1.x or higher.

### Upgrade process

1. Backup/copy custom configurations made to Yoda version 2.1.x
To view what files were changed from the defaults, run `git diff`.

2. After ensuring the configurations are stored safely in another folder, reset the Yoda folder using `git stash` or when you want to delete all changes made: `git reset --hard`.

3. Check out the `development` tag of the Yoda Git repository:
```bash
git checkout development
```

4. Set the Yoda version to `development` in the configuration:
```yaml
yoda_version: development
```

5. Set the new landing page configuration parameters. Example:
```yaml
landingpage_theme: "uu"
landingpage_publisher: "Utrecht University"
landingpage_contact_name: "Research data management support"
landingpage_contact_url: "https://www.uu.nl/en/research/research-data-management/contact"
```

6. OIDC token validation has been hardened in Yoda v2.1.5 and later. As a result, contents of some existing
variables are now used for validating tokens: `oidc_client_id`, `oidc_jwks_uri` and `oidc_jwt_issuer`
(`sram_oidc_client_id`, `sram_oidc_jwks_uri` and `sram_oidc_jwt_issuer` for SRAM). Please check that these
are set correctly before upgrading from a version earlier than v2.1.5; otherwise authentication might fail due
to Yoda being unable to validate OIDC tokens.

7. It is recommended to explicitly set the Ansible interpreter path in the `group_vars` (if the Yoda environment servers all
have the same Linux distribution) or in the `host_vars` (if they have different Linux distributions) in order to prevent
problems with Ansible using a different interpreter than expected.

    For EL 9 environments:
    ```yaml
    ansible_python_interpreter: /usr/bin/python3.9
    ```

    For Ubuntu 24.04 LTS environments:
    ```yaml
    ansible_python_interpreter: /usr/bin/python3.12
    ```

8. Install all Ansible collections needed to deploy Yoda:
```bash
ansible-galaxy collection install -r requirements.yml
```

9. Run the Ansible playbook in check mode:
```bash
ansible-playbook -i <path-to-your-environment> playbook.yml --check
### EXAMPLE ###
ansible-playbook -i /environments/development/allinone playbook.yml --check
```

10. If the playbook has finished successfully in check mode, run the Ansible playbook normally:
```bash
ansible-playbook -i <path-to-your-environment> playbook.yml
### EXAMPLE ###
ansible-playbook -i /environments/development/allinone playbook.yml
```

11. Update publication endpoints if there are published packages (DataCite, landingpages and OAI-PMH):
```bash
irule -r irods_rule_engine_plugin-irods_rule_language-instance -F /etc/irods/yoda-ruleset/tools/update-publications.r
```

12. Manually restart Apache on all portal and WebDAV servers,
example:

    On Ubuntu:
    ```bash
    sudo systemctl restart apache2
    ```

    On RHEL:
    ```bash
    sudo systemctl restart httpd
    ```

12. Manually restart the portal application on all portal servers
```bash
sudo touch /var/www/yoda/yoda.wsgi /var/www/yoda/yoda_debug.wsgi
```
