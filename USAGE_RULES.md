# 使用规则与数据说明

这是自托管的小米体重同步工具，不提供云服务，也不代替 Garmin 或小米官方应用。

## 使用规则

1. 只登录本人拥有或已经获得明确授权的 Garmin 和小米 / Mi Fitness 账号。
2. 不要把它开放成公共网站。
3. 不要把账号密码、OAuth Token 或短信验证码交给不可信的人或服务。
4. 不要用它绕过第三方平台的访问限制、风控、付费限制、地区限制或账号规则。
5. 体重数据可能不完整或不准确，不应作为医疗诊断或治疗依据。

相关条款：

- Garmin Terms of Use: https://www.garmin.com/en-US/legal/terms-of-use/
- Garmin Connect Privacy Policy: https://www.garmin.com/en-US/privacy/connect/policy/
- Xiaomi Privacy: https://privacy.mi.com/all/en_GB/
- Xiaomi Account Privacy: https://privacy.mi.com/globalmiaccount/en_US/

## 账号风险

登录 Garmin 和小米时，平台可能要求验证码、限制自动化访问、使 Token 失效或暂时锁定账号。这些由第三方规则决定。

## 会保存在本机的内容

默认不上传到本项目自己的服务器。常见路径：

| 路径 | 内容 |
|---|---|
| `garmin-weight-sync/users.json` | 小米与 Garmin 账号配置 |
| `garmin-weight-sync/config/` | 登录 Token 等 |
| `garmin-weight-sync/data/` | 拉取到的体重数据 |
| `garmin-weight-sync/.garth/`、`.garminconnect/` | Garmin 会话 |
| 生成的 `.fit` | 准备上传的体重文件 |

这些文件已在 `.gitignore` 中，不要提交到 Git。
