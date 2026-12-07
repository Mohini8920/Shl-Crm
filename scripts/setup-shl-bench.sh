#!/usr/bin/bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BENCH_DIR="${1:-$ROOT/frappe-bench}"
SITE_NAME="${2:-${SHL_SITE_NAME:-shl.localhost}}"
DB_ROOT_PASSWORD="${DB_ROOT_PASSWORD:-}"
ADMIN_PASSWORD="${ADMIN_PASSWORD:-}"
REDIS_HOST="${SHL_REDIS_HOST:-redis}"

if [[ -z "$DB_ROOT_PASSWORD" || -z "$ADMIN_PASSWORD" ]]; then
	echo "Set DB_ROOT_PASSWORD and ADMIN_PASSWORD before running this script." >&2
	exit 1
fi

mkdir -p "$(dirname "$BENCH_DIR")"
if [[ ! -d "$BENCH_DIR" ]]; then
	bench init "$BENCH_DIR" --frappe-branch version-16
fi

cd "$BENCH_DIR"
bench set-mariadb-host mariadb
bench set-redis-cache-host "redis://${REDIS_HOST}:6379"
bench set-redis-queue-host "redis://${REDIS_HOST}:6379"
bench set-redis-socketio-host "redis://${REDIS_HOST}:6379"
bench set-config developer_mode 1
bench set-config server_script_enabled 1

bench get-app --branch version-16 erpnext https://github.com/frappe/erpnext.git
bench get-app --branch version-16 hrms https://github.com/frappe/hrms.git
bench get-app "$ROOT"
bench get-app "$ROOT/shl"

if ! bench --site "$SITE_NAME" show-config >/dev/null 2>&1; then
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
