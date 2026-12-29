cd ~/testing
cat << 'EOF' > capstone.sh
#!/bin/bash

# Use environment variable if set, otherwise default to "dev"
ENV_NAME="${DEPLOY_ENV:-dev}"
NEW_USER="app_service"
APP_FOLDER="/opt/app_service_data"

# 1. Root check
if [ "$EUID" -ne 0 ]; then
    echo "Error: Run with sudo (e.g., sudo ./capstone.sh)"
    exit 1
fi

echo "=== Running Capstone Setup [$ENV_NAME] ==="

# 2. Create user if missing
if id "$NEW_USER" &>/dev/null; then
    echo "[SKIP] User '$NEW_USER' already exists."
else
    useradd -m -s /bin/bash "$NEW_USER"
    echo "[DONE] Created user '$NEW_USER'."
fi

# 3. Create folder & set ownership/permissions
mkdir -p "$APP_FOLDER"
chown "$NEW_USER":"$NEW_USER" "$APP_FOLDER"
chmod 750 "$APP_FOLDER"
echo "[DONE] Configured $APP_FOLDER (750, owner: $NEW_USER)."

# 4. Run system health check
echo ""
echo "=== System Health Report ==="
echo "Timestamp   : $(date)"
echo "Memory      : $(free -h | awk '/^Mem:/ {print $7 " available / " $2 " total"}')"
echo "Disk (/)    : $(df -h / | awk 'NR==2 {print $5 " used (" $4 " free)"}')"
echo "Top Process : $(ps -eo comm,%cpu --sort=-%cpu | sed -n '2p')"

# 5. Verify permissions
echo ""
echo "=== Folder Verification ==="
ls -ld "$APP_FOLDER"
EOF

chmod +x capstone.sh
sudo -E ./capstone.sh