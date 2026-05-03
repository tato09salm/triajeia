#!/bin/bash
sed -i "s/^#listen_addresses = 'localhost'/listen_addresses = '*'/" /etc/postgresql/17/main/postgresql.conf
grep -q "host all all 172.17.0.0/16 trust" /etc/postgresql/17/main/pg_hba.conf || echo "host all all 172.17.0.0/16 trust" >> /etc/postgresql/17/main/pg_hba.conf
systemctl restart postgresql@17-main
