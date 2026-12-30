# 1.3-linux-for-engineers

Capstone work for **fde-capstone-aakash-raj** � 1.3-linux-for-engineers

## Overview
An automated Linux system administration and health-check shell script (`capstone.sh`) built in Bash. The script enforces root execution, idempotently provisions a dedicated service user (`app_service`), configures a restricted application data directory (`/opt/app_service_data`) with `750` permissions, reads deployment environment variables (`DEPLOY_ENV`), and outputs a real-time system health summary covering memory, disk usage, and top CPU processes.

## Features
- **Environment Variable Support (`DEPLOY_ENV`):** Reads `DEPLOY_ENV` from the active shell environment and safely defaults to `"dev"` when unset (`${DEPLOY_ENV:-dev}`).
- **Root Privilege Enforcement (`$EUID`):** Checks that the script is executed with root privileges (`EUID -eq 0`) before making system-level changes.
- **Idempotent User Provisioning (`useradd`):** Checks if `app_service` already exists via `id` before creating the account with a home directory (`-m`) and `/bin/bash` shell (`-s`).
- **Directory & Permission Hardening (`chown` / `chmod`):** Creates `/opt/app_service_data`, assigns ownership to `app_service:app_service`, and restricts access to `750` (`rwxr-x---`).
- **System Health Reporting:** Reports current timestamp (`date`), available vs. total RAM (`free -h`), root filesystem utilization (`df -h /`), and the highest CPU-consuming process (`ps`).
- **Permission Verification:** Runs `ls -ld` on `/opt/app_service_data` at the end of execution to confirm ownership and mode bits.

## Project Structure
```text
1.3-linux/
├── README.md
└── capstone.sh       # Automated user, permission, and system health setup script
```

## Prerequisites
- Linux environment (Ubuntu/Debian/RHEL or WSL2 on Windows)
- Bash shell (`/bin/bash`)
- `sudo` privileges

## How to Customize Configuration
You can adjust target user, directory, or environment defaults directly at the top of `capstone.sh` or via environment variables at runtime:

1. **Change Target User or Folder (`capstone.sh`)**
   ```bash
   NEW_USER="app_service"
   APP_FOLDER="/opt/app_service_data"
   ```

2. **Override Environment at Runtime (`DEPLOY_ENV`)**
   Pass `DEPLOY_ENV` inline using `sudo -E` to preserve your exported environment variable:
   ```bash
   export DEPLOY_ENV=prod
   sudo -E ./capstone.sh
   ```

## How to Run
1. **Make the Script Executable**
   ```bash
   chmod +x capstone.sh
   ```

2. **Execute with `sudo -E`**
   *(Use `-E` so custom environment variables like `DEPLOY_ENV` carry into the root session.)*
   ```bash
   sudo -E ./capstone.sh
   ```

3. **Sample Output**
   ```text
   === Running Capstone Setup [dev] ===
   [DONE] Created user 'app_service'.
   [DONE] Configured /opt/app_service_data (750, owner: app_service).

   === System Health Report ===
   Timestamp   : Wed Dec 30 13:15:00 IST 2026
   Memory      : 6.2Gi available / 7.7Gi total
   Disk (/)    : 18% used (82G free)
   Top Process : python3 12.4

   === Folder Verification ===
   drwxr-x--- 2 app_service app_service 4096 Dec 30 13:15 /opt/app_service_data
   ```

## Notes
- **Why `sudo -E`?** By default, `sudo` resets user environment variables for security. Passing `-E` (`--preserve-env`) ensures `DEPLOY_ENV` is passed into `capstone.sh` instead of falling back to `dev`.
- **Safe Re-Runs:** Re-running `capstone.sh` safely skips user creation if `app_service` already exists and reapplies ownership and `750` permissions without error.

## Tasks
- [X] Complete assignment
- [X] Add notes
- [X] Submit for review
