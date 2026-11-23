# Garmin Sync Panel

只保留小米 / Mi Fitness 体重同步到 Garmin Connect。

运动同步、健康数据、Web 面板、日报、邮件和 AI 分析已从本仓库移除。

## 用法

详细步骤见 [garmin-weight-sync/README.md](garmin-weight-sync/README.md)。

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

cd garmin-weight-sync
# 配置 users.json 后：
../.venv/bin/python src/xiaomi/login.py --config users.json
../.venv/bin/python src/main.py --config users.json --sync
```

在仓库根目录也可以直接跑同步：

```bash
.venv/bin/python main.py --config garmin-weight-sync/users.json --sync
```

`--fit` 只生成 FIT 文件，不上传。`--sync` 会生成并上传到 Garmin。

每日定时示例在 `deploy/garmin-sync-daily.service` 和 `deploy/garmin-sync-daily.timer`。

账号与数据边界见 [USAGE_RULES.md](USAGE_RULES.md)。
