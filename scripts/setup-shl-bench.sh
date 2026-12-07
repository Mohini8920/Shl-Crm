#!/usr/bin/bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BENCH_DIR="${1:-$ROOT/frappe-bench}"
SITE_NAME="${2:-${SHL_SITE_NAME:-shl.localhost}}"
DB_ROOT_PASSWORD="${DB_ROOT_PASSWORD:-}"
ADMIN_PASSWORD="${ADMIN_PASSWORD:-}"
REDIS_HOST="${SHL_REDIS_HOST:-redis}"
CRM_SOURCE="${SHL_CRM_SOURCE:-$ROOT}"

if [[ -z "$DB_ROOT_PASSWORD" || -z "$ADMIN_PASSWORD" ]]; then
	echo "Set DB_ROOT_PASSWORD and ADMIN_PASSWORD before running this script." >&2
	exit 1
fi

mkdir -p "$(dirname "$BENCH_DIR")"
if [[ ! -d "$BENCH_DIR" ]]; then
	bench init "$BENCH_DIR" --frappe-branch version-16
fi

cd "$BENCH_DIR"
mkdir -p "$BENCH_DIR/.shl-sources"
ln -sfn "$CRM_SOURCE" "$BENCH_DIR/.shl-sources/crm"
ln -sfn "$CRM_SOURCE/shl" "$BENCH_DIR/.shl-sources/shl"
bench set-mariadb-host mariadb
bench set-redis-cache-host "redis://${REDIS_HOST}:6379"
bench set-redis-queue-host "redis://${REDIS_HOST}:6379"
bench set-redis-socketio-host "redis://${REDIS_HOST}:6379"
bench set-config developer_mode 1
bench set-config server_script_enabled 1

if [[ ! -d apps/erpnext ]]; then
	bench get-app --branch version-16 erpnext https://github.com/frappe/erpnext.git
fi
if [[ ! -d apps/hrms ]]; then
	bench get-app --branch version-16 hrms https://github.com/frappe/hrms.git
fi
if [[ ! -e apps/crm ]]; then
	bench get-app --soft-link "$BENCH_DIR/.shl-sources/crm"
fi
if [[ ! -e apps/shl ]]; then
	bench get-app --soft-link "$BENCH_DIR/.shl-sources/shl"
fi

if [[ ! -f "sites/$SITE_NAME/site_config.json" ]]; then
	bench new-site "$SITE_NAME" \
		--mariadb-root-password "$DB_ROOT_PASSWORD" \
		--admin-password "$ADMIN_PASSWORD" \
		--no-mariadb-socket
fi

for app in erpnext hrms crm shl; do
	if ! bench --site "$SITE_NAME" list-apps | grep -Eq "^${app}([[:space:]]|$)"; then
		bench --site "$SITE_NAME" install-app "$app"
	fi
done

bench --site "$SITE_NAME" migrate
bench --site "$SITE_NAME" clear-cache
bench --site "$SITE_NAME" execute shl.permissions.sync_employee_permissions
