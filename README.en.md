# Garmin Sync Panel

This repository now only syncs Xiaomi / Mi Fitness weight data to Garmin Connect.

Activity sync, health sync, the web panel, daily reports, email, and AI analysis have been removed.

## Usage

See [garmin-weight-sync/README.md](garmin-weight-sync/README.md).

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

cd garmin-weight-sync
../.venv/bin/python src/xiaomi/login.py --config users.json
../.venv/bin/python src/main.py --config users.json --sync
```

From the repository root:

```bash
.venv/bin/python main.py --config garmin-weight-sync/users.json --sync
```

`--fit` writes FIT files only. `--sync` generates them and uploads to Garmin.

A daily timer example is in `deploy/garmin-sync-daily.service` and `deploy/garmin-sync-daily.timer`.

Account and data boundaries are in [USAGE_RULES.md](USAGE_RULES.md).
