#!/bin/bash
set -e

# The bundled development MariaDB service has no TLS, but MariaDB 11.4+
# clients require it by default. Preserve any custom client configuration.
if [ ! -e "$HOME/.my.cnf" ]; then
    printf '[client]\nskip-ssl\n' > "$HOME/.my.cnf"
fi

if [ -d "/home/frappe/frappe-bench/apps/frappe" ]; then
    echo "Bench already exists, skipping init"
    cd frappe-bench
    # A failed new-site can leave the bench directory with an empty database.
    # Do not start it or recreate its database automatically on a restart.
    if ! installed_apps=$(bench --site crm.localhost list-apps) ||
        ! grep -Eq '^crm([[:space:]]|$)' <<< "$installed_apps" ||
        ! grep -Eq '^hrms([[:space:]]|$)' <<< "$installed_apps" ||
        ! grep -Eq '^shl([[:space:]]|$)' <<< "$installed_apps"; then
        echo "SHL site is not ready. Check the database connection and earlier setup logs before restarting." >&2
        exit 1
    fi
    exec bench start
else
    echo "Creating new bench..."
fi

bench init --skip-redis-config-generation frappe-bench --version version-16

cd frappe-bench

# Use containers instead of localhost
bench set-mariadb-host mariadb
bench set-redis-cache-host redis://redis:6379
bench set-redis-queue-host redis://redis:6379
bench set-redis-socketio-host redis://redis:6379

# Remove redis, watch from Procfile
sed -i '/redis/d' ./Procfile
sed -i '/watch/d' ./Procfile

bench get-app --branch version-16 erpnext https://github.com/frappe/erpnext.git
bench get-app --branch version-16 hrms https://github.com/frappe/hrms.git
bench get-app /workspace
bench get-app /workspace/shl

bench new-site crm.localhost \
    --force \
    --mariadb-root-password "$DB_ROOT_PASSWORD" \
    --admin-password "$ADMIN_PASSWORD" \
    --no-mariadb-socket

bench --site crm.localhost install-app erpnext
bench --site crm.localhost install-app hrms
bench --site crm.localhost install-app crm
bench --site crm.localhost install-app shl
bench --site crm.localhost set-config developer_mode 1
bench --site crm.localhost set-config mute_emails 1
bench --site crm.localhost set-config server_script_enabled 1
bench --site crm.localhost clear-cache
bench use crm.localhost

exec bench start
