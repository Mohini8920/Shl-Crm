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

## Windows with VS Code Dev Containers

1. Install Docker Desktop and enable its WSL2 engine.
2. In PowerShell, copy the example and edit the local credentials:

   ```powershell
   Copy-Item .devcontainer/.env.example .devcontainer/.env
   code .devcontainer/.env
   ```

   Set unique local passwords. Do not commit `.env`.
3. Open the repository folder in VS Code and run **Dev Containers: Reopen in Container**.
4. Wait for the first setup to finish. It downloads the version-16 apps, installs them on `shl.localhost`, and runs migrations.
5. In the Dev Container terminal:

   ```bash
   cd /workspace/frappe-bench
   bench start
   ```

6. Open `http://shl.localhost:8000/crm`. Sign in as `Administrator` with the `ADMIN_PASSWORD` set in `.devcontainer/.env`.

The first setup can take several minutes. Later, reopen the container and run `bench start` from `/workspace/frappe-bench`.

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
