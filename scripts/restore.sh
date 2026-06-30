#!/bin/bash

BACKUP_FILE="../backups/currencies_backup.db"
DATABASE_FILE="../currencies.db"

if [ ! -f "$BACKUP_FILE" ]; then
    echo "Backup file not found!"
    exit 1
fi

cp "$BACKUP_FILE" "$DATABASE_FILE"

echo "Database restored successfully."