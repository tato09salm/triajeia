#!/bin/bash
sed -i "s/^#listen_addresses = 'localhost'/listen_addresses = '*'/" /etc/postgresql/17/main/postgresql.conf
echo "host all all 0.0.0.0/0 trust" >> /etc/postgresql/17/main/pg_hba.conf
systemctl restart postgresql@17-main
