# 部署

本仓库只做小米体重同步到 Garmin。

```bash
cd /opt/garmin-sync
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

在 `garmin-weight-sync/users.json` 写入小米和 Garmin 账号，然后：

```bash
cd garmin-weight-sync
../.venv/bin/python src/xiaomi/login.py --config users.json
../.venv/bin/python src/main.py --config users.json --sync
```

开机后每天 06:30 跑一次时，把 `deploy/garmin-sync-daily.service` 和 `deploy/garmin-sync-daily.timer` 拷到 systemd，并把里面的 `/opt/garmin-sync` 改成实际路径：

```bash
sudo cp deploy/garmin-sync-daily.service deploy/garmin-sync-daily.timer /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now garmin-sync-daily.timer
```

也可以用 `garmin-weight-sync` 自带的 Docker 说明：`garmin-weight-sync/DOCKER_SETUP.md`。
