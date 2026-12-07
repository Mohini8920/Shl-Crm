# SHL Management System setup

## Compatibility

Use Frappe Framework, ERPNext, HRMS, and CRM on the Frappe `version-16` line:

- Frappe `>=16.60.0,<17.0.0`
- ERPNext `>=16.50.0,<17.0.0`
- HRMS `>=16.0.0,<17.0.0`
- CRM `>=2.0.0`

The `crm` and `hrms` apps remain separate upstream applications. The `shl` app is a small integration app that defines SHL roles, role profiles, module guards, branding defaults, and employee self-service support.

## Prerequisites

- A Linux or WSL2 host
- Bench, Python 3.10+, Node 20.19+/22.12+, MariaDB, and Redis
- Environment variables `DB_ROOT_PASSWORD` and `ADMIN_PASSWORD`
- Restorable staging database and files backup

## Setup

From the repository:

```bash
export DB_ROOT_PASSWORD='<database-root-password>'
export ADMIN_PASSWORD='<initial-administrator-password>'
./scripts/setup-shl-bench.sh /path/to/frappe-bench shl.localhost
```

The script installs ERPNext, HRMS, CRM, and SHL, creates or reuses the site, runs migrations, and synchronizes Employee User Permissions.

## Backups

Before migration or app installation:

```bash
bench --site shl.localhost backup --with-files
```

Before restoring, stop writes and test restoration on a clone. Never use app uninstall as the only rollback.
