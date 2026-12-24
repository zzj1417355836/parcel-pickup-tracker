# parcel-pickup-sms-component（安卓取件码组件）

一个可复用的安卓取件码抓取组件：定时查询安卓手机上的短信服务，解析菜鸟驿站等取件短信里的取件码、店铺和快递公司，去重后把新包裹以 JSON 交给上层（清单界面、AI 助手、通知服务都可以接）。

这是从个人自用版本整理出的通用组件：不含任何个人店铺、取件码、账号、密钥或设备信息，配置全部通过环境变量注入。

## 组件边界

组件只做三件事：

1. **抓取**：向手机端 SmsForwarder 服务发签名请求，拉取收件箱短信（经 Tailscale 组网）。
2. **解析**：只挑含取件关键词的短信，提取取件码（如 `27-4-3001`）、店铺、快递公司；无关短信直接忽略、永不输出。
3. **去重**：按「店铺 + 取件码 + 短信日期」去重——取件码是货架位置、会复用，同码新包裹不会被误跳。首次运行只把已有旧短信记入去重名单、不汇报。

清单界面、货架位置提示、通知方式都属于上层，不在本组件内。

## 接口

命令行（输出一行 JSON）：

```bash
set -a; source ./config.env; set +a
PYTHONPATH=src python3 -m parcel_pickup_sms
# {"seed": false, "new": [{"code": "27-4-3001", "station": "...", "carrier": "韵达", "date_ms": ..., "content": "..."}]}
# {"seed": false, "new": []}          已验证：无新件
# {"error": "...", "fail_count": 3}   查询失败，覆盖不明（不等于没有新快递）
```

作为 Python 库：

```python
from parcel_pickup_sms import PickupSmsClient, parse_pickup_sms

result = PickupSmsClient().poll()          # 配置走环境变量
for parcel in result.get("new", []):
    print(parcel["station"], parcel["code"])
```

## 组成

| 文件 | 说明 |
| --- | --- |
| `src/parcel_pickup_sms/__init__.py` | 组件本体：解析器 + 查询/去重客户端 |
| `src/parcel_pickup_sms/__main__.py` | 命令行入口 |
| `tests/test_parse.py` | 解析器单元测试 |
| `docs/setup-android.md` | 安卓手机端搭建：SmsForwarder + Tailscale |
| `docs/scheduling.md` | 定时抓取节奏与静默通知规则 |
| `examples/config.example.env` | 配置示例 |
| `SKILL.md` | 给 AI 助手用的集成与排障说明 |

## 快速开始

1. 按 `docs/setup-android.md` 在安卓手机上搭好短信查询服务。
2. 复制 `examples/config.example.env` 为 `config.env`，填自己的服务地址和密钥文件路径。
3. 运行上面的命令行验证；再按 `docs/scheduling.md` 挂定时任务（推荐每 30 分钟、白天窗口、静默抓取、有新快递才通知）。

## 隐私

- 短信查询接口能看到手机上的全部短信；组件只解析取件相关短信。
- 签名密钥只存本地文件（权限 600），不要提交到仓库，不要贴进聊天。
- 仓库里不要放真实取件码、店铺照片、设备名或内网地址。
