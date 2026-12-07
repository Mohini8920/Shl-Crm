#!/bin/bash
set -e

# The bundled development MariaDB service has no TLS, but MariaDB 11.4+
# clients require it by default. Preserve any custom client configuration.
if [ ! -e "$HOME/.my.cnf" ]; then
    printf '[client]\nskip-ssl\n' > "$HOME/.my.cnf"
fi

if [ ! -d "/home/frappe/frappe-bench/apps/frappe" ]; then
    echo "Creating new bench..."
    bench init --skip-redis-config-generation frappe-bench --frappe-branch version-16
fi

cd frappe-bench

bench set-mariadb-host mariadb
bench set-redis-cache-host redis://redis:6379
bench set-redis-queue-host redis://redis:6379
bench set-redis-socketio-host redis://redis:6379

if [ ! -d apps/erpnext ]; then
    bench get-app --branch version-16 erpnext https://github.com/frappe/erpnext.git
fi
if [ ! -d apps/hrms ]; then
    bench get-app --branch version-16 hrms https://github.com/frappe/hrms.git
fi
if [ ! -e apps/crm ]; then
    bench get-app --soft-link /workspace/crm
fi
if [ ! -e apps/shl ]; then
    bench get-app --soft-link /workspace/crm/shl
fi

if [ ! -f "sites/shl.localhost/site_config.json" ]; then
    bench new-site shl.localhost \
        --mariadb-root-password "$DB_ROOT_PASSWORD" \
        --admin-password "$ADMIN_PASSWORD" \
        --no-mariadb-socket
fi

installed_apps=$(bench --site shl.localhost list-apps)
for app in erpnext hrms crm shl; do
    if ! grep -Eq "^${app}([[:space:]]|$)" <<< "$installed_apps"; then
        bench --site shl.localhost install-app "$app"
    fi
done

bench --site shl.localhost set-config developer_mode 1
bench --site shl.localhost set-config mute_emails 1
bench --site shl.localhost set-config server_script_enabled 1
bench --site shl.localhost clear-cache
bench --site shl.localhost migrate
if [ ! -f sites/.shl-assets-built ]; then
    bench build --app crm
    bench build --app hrms
    bench build --app shl
    touch sites/.shl-assets-built
fi
bench use shl.localhost

exec bench start
