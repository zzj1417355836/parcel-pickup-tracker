# Parcel Pickup Tracker（取快递）

完整的取件码追踪方案通用版：待取清单按店铺分组、货架物理位置提示、短信粘贴/手动录入、左右滑操作。安卓短信自动抓取是**可选附加组件**，不装也能用。

不含任何个人店铺、取件码、账号、密钥、照片或设备信息。个人配置全部通过本地配置和环境变量注入。

## 默认主题预览

黑白线条小熊 + 星星主题，采用紧凑的待取清单、货架位置提示与左右滑操作。

![默认主题预览（全部为示例数据）](docs/images/default-theme.png)

> 预览图使用示例店铺、取件码和货架位置，不包含个人取件记录。

## 功能

- 按店铺分组的待取清单，一列紧凑行，单手可扫；放久未取（默认 3 天）标红
- 右滑标记已取（带撤销），左滑露出「改 / 删除」（删除需二次确认），点圆圈也可标记
- 已取历史可恢复；重复录入自动跳过
- 货架位置提示：提示货架在店里的楼层、左右、排位，一行短句，而不是拆取件码数字
- 两种网页录入：粘贴取件短信自动提取取件码和店铺、手动录入；截图识别是 AI 助手等上层集成的扩展能力
- 安卓短信组件按「店铺 + 取件码 + 短信日期」去重；网页避免同店铺、同码、同日期的待取记录重复录入

## 使用方式一览

| 方式 | 当前状态 | 适合场景 |
| --- | --- | --- |
| 本地网页 | 已实现 | 无服务器、本地使用 |
| GitHub Pages / 静态托管 | 可部署，需按教程配置 | 手机或电脑通过网址访问 |
| 手机主屏幕网页 App | 部署后可添加 | 像 App 一样快捷打开 |
| 原生 Android / iOS App | 二次开发 | 独立安装包与原生功能 |
| 微信小程序 | 二次开发 | 微信内访问或正式发布 |
| AI 助手 / 自动化 | 技能文档与短信组件已提供，需接入 | 截图识别、定时抓取及录入 |

## 快速开始

### 方式一：直接使用网页（无需后端）

1. 点击 [Code → Download ZIP](https://github.com/zzj1417355836/parcel-pickup-tracker/archive/refs/heads/main.zip) 下载仓库并解压。
2. 用浏览器打开 `app/index.html`，也可以在项目根目录启动本地服务：

   ```bash
   python3 -m http.server 8000 --directory app
   ```

   打开 <http://localhost:8000>。若使用其他静态托管（例如 Cloudflare Pages），将发布目录设置为 `app/`，无需构建命令。

3. 点击小熊旁边的「+」，粘贴取件短信或手动填写取件码、店铺、快递公司和日期，核对后点击「录入」。
4. 右滑或点击圆圈标记已取，左滑编辑或删除；在「已取记录」中可以恢复包裹。

页面自带一条示例包裹，可自行删除。数据保存在当前浏览器的 localStorage，换设备、浏览器或清除网站数据后不会自动同步。网页无需安装安卓组件。

### 方式二：使用 GitHub Actions + GitHub Pages 部署网页

适合希望在手机上随时通过网址打开清单的用户。不需要服务器，也不需要配置短信密钥。

1. Fork 本仓库（仓库所有者直接使用自己的仓库即可）。
2. 打开仓库 **Settings → Pages → Build and deployment**，将 **Source** 设为 **GitHub Actions**。若 Actions 未启用，先进入 **Actions** 页面启用。
3. 回到 Code，点击 **Add file → Create new file**，文件名填写 `.github/workflows/pages.yml`，粘贴下面的内容并提交到 `main`。

   ```yaml
   name: Deploy Parcel Pickup Tracker

   on:
     push:
       branches: [main]
       paths:
         - 'app/**'
         - '.github/workflows/pages.yml'
     workflow_dispatch:

   permissions:
     contents: read
     pages: write
     id-token: write

   concurrency:
     group: github-pages
     cancel-in-progress: false

   jobs:
     deploy:
       runs-on: ubuntu-latest
       environment:
         name: github-pages
         url: ${{ steps.deployment.outputs.page_url }}
       steps:
         - uses: actions/checkout@v4
         - uses: actions/configure-pages@v5
         - uses: actions/upload-pages-artifact@v3
           with:
             path: app
         - name: Deploy to GitHub Pages
           id: deployment
           uses: actions/deploy-pages@v4
   ```

4. 进入 **Actions → Deploy Parcel Pickup Tracker → Run workflow**，选中 `main` 后运行。
5. 等部署成功，在 **Settings → Pages** 查看实际访问地址。默认格式为 `https://<你的用户名>.github.io/parcel-pickup-tracker/`。以后修改 `app/` 并推送到 main 会自动更新网页。

> GitHub Pages 只发布静态网页，不执行 Python 短信抓取程序。网站本身公开可访问，但正常录入的数据存在每台设备的浏览器中；切勿将个人取件码、短信或密钥写进 HTML 或提交仓库。

官方说明：[配置 Pages 发布源](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site) / [使用 Actions 自动部署网站](https://docs.github.com/en/get-started/start-your-journey/deploying-your-website-automatically)。

### 方式三：手机 App 方式（iOS / Android）

**现成可用：添加到手机主屏幕。** 先按方式二部署网页，或者使用你自己的 HTTPS 静态网站地址。

- **iPhone / iPad**：Safari 打开网页 → 分享 → 添加到主屏幕 →（如有）开启“作为网页 App 打开”→ 添加。
- **Android**：Chrome 打开网页 → 右上角菜单 → 添加到主屏幕或“安装并创建快捷方式”→ 添加。
- 之后直接点击桌面上的取快递图标使用；不需要从应用商店下载，也不用配置短信组件。

此方式复用网页，不是独立原生安装包。当前仓库没有 PWA 离线缓存、APK 或 IPA；不能保证断网打开，也不能直接读取手机短信。Safari、桌面网页 App、不同浏览器和不同站点的存储可能彼此独立。

**二次开发：打包为原生 App。** 如需独立 Android / iOS 应用，可在自己的项目中使用 Capacitor 封装 `app/`。下面是开发起点，不是仓库已有的打包产物：

```bash
# 项目根目录，先按 Capacitor 官方文档准备 Node.js 和移动端 SDK
npm init -y
npm install @capacitor/core @capacitor/android @capacitor/ios
npm install -D @capacitor/cli
npx cap init "Parcel Pickup" "com.example.parcelpickup" --web-dir app
npx cap add android
npx cap add ios
npx cap sync
# Android Studio / Xcode 分别打开目标平台
npx cap open android
npx cap open ios
```

使用自己的 App ID；仅开发 Android 时可跳过 iOS 相关步骤。iOS 需要 macOS 和 Xcode，Android 需要 Android Studio。打包前应实机验证滑动交互、数据存储、屏幕适配；签名、发布、通知和跨设备同步仍需自行实现。项目未验证 Capacitor 实机打包。

参考：[iOS 主屏幕网页 App](https://support.apple.com/zh-cn/guide/iphone/iphea86e5236/ios) · [Chrome 网站快捷方式](https://support.google.com/chrome/answer/15085120?co=GENIE.Platform%3DAndroid) · [Capacitor 接入指南](https://capacitorjs.com/docs/getting-started)。

### 方式四：微信小程序

当前未提供可直接导入微信开发者工具的小程序工程，以下是两种可选接入路线：

- **快速接入 H5**：先部署 `app/` 到符合微信要求的 HTTPS 域名；使用自己的小程序 AppID 在微信开发者工具创建项目，若账号支持 `web-view`，在小程序后台配置业务域名，然后创建网页容器：
  
  ```xml
  <!-- pages/index/index.wxml：替换为你已部署且配置完成的 HTTPS 地址 -->
  <web-view src="https://example.com/parcel/"></web-view>
  ```

  预览并在真机检查页面加载、左右滑和数据保存；账号资格、域名核验及提交审核以微信后台实际要求为准。GitHub Pages 默认域名未必符合要求，也不保证国内网络可达。

- **原生小程序（推荐用于正式发布）**：在微信开发者工具创建原生小程序，将 `app/index.html` 的界面改写为 WXML/WXSS/JS，把待取清单、录入、编辑、已取记录等逻辑接入页面；使用 `wx.setStorageSync` / `wx.getStorageSync` 实现本地存储。截图识别、通知、跨设备同步需另行实现，不能把浏览器 localStorage 直接当作小程序数据库。

不论选择哪条路线，都不要把用户的短信、取件码、服务签名密钥放入前端源码。参考 [微信小程序开发文档](https://developers.weixin.qq.com/miniprogram/dev/framework/)。

### 方式五：AI 助手 / 自动化平台接入

1. 将 [SKILL.md](SKILL.md) 提供给支持技能或项目指令的 AI 助手作为行为规范。
2. 给助手配置个人私有的待取清单和店内货架指南。可粘贴短信、提交截图供具备图像识别能力的助手提取，或手动录入；核对提取结果后再保存。
3. 如果需要安卓短信自动抓取，用下节组件定时获取 `new` 数组，接到助手的清单动作或独立通知服务；没有新件时保持静默。
4. 若需要网页、App、小程序共享同一份清单，应另建带认证和访问控制的私有后端，前端调用同一组接口，做好备份。仓库现有网页和短信组件可以分别运行，不代表已实现多端同步。

## 数据模型（上层实现参考）

```text
Parcel  { id, code, station, carrier, arrived_date, status: pending|picked, picked_at }
Station { name, guide_text, shelves: { "<货架号>": "<物理位置一句话>" }, photos: [] }
```

建议的动作接口：`add_parcel`、`add_parcels`、`update_parcel`、`delete_parcel`、`mark_picked`、`restore_parcel`、`list_pending`、`get_state`、`update_station_guide`。界面可用任何前端实现（网页、App、小程序、AI 助手空间），规则见 `SKILL.md`。

## 可选附加组件：安卓取件码自动抓取

`components/android-sms/` 提供短信查询、解析及去重功能，输出 JSON 供清单、通知服务或 AI 助手接入。**当前没有连接网页 localStorage 的自动同步接口**；仅运行组件不会自动更新 GitHub Pages 上的清单。

### 1. 配置安卓手机

按 [手机端搭建指南](components/android-sms/docs/setup-android.md) 安装 SmsForwarder 和 Tailscale：

- 开启主动控制服务端、签名校验和远程查短信，关闭其他远程功能，授予短信和通知类短信权限。
- 手机与执行抓取的机器加入同一 tailnet；使用 Tailscale Serve 在私有网络提供 HTTPS 服务。
- 签名密钥存放于抓取机器上的私有文件，不要公开短信服务或将密钥提交至仓库。

### 2. 本地运行并验证

需要 Python 3、curl 和能访问手机服务的网络环境，无需安装额外 Python 依赖。

```bash
cd components/android-sms
cp examples/config.example.env config.env
chmod 600 config.env
```

编辑 `config.env`（仅保存在本机）：

```bash
SMS_RELAY_URL=https://your-device.your-tailnet.ts.net
SMS_RELAY_SECRET_FILE=/absolute/path/to/secret.txt
SMS_STATE_DIR=/absolute/path/to/private-state
# SMS_RELAY_PROXY=http://127.0.0.1:8080
```

将实际签名密钥保存到上述文件，并执行 `chmod 600 /absolute/path/to/secret.txt`。运行：

```bash
set -a
source ./config.env
set +a
PYTHONPATH=src python3 -m parcel_pickup_sms
```

- `{"seed": true, "new": []}`：首次成功查询，建立去重记录，不将历史短信误认为新包裹。
- `{"seed": false, "new": []}`：本次查询成功，未发现新的可识别取件短信。
- `new` 非空：包含新取件码、店铺、快递公司、短信日期和部分原文，交给你的上层系统处理。
- `error`：查询失败，不能视为没有新快递。组件的命令行当前即使返回 error JSON 也可能退出码为 0，因此自动化需要检查 JSON 内容。

默认每次读取最近 30 条收件箱短信，离线过久可能漏掉旧消息。真实服务号短信抓取成功才算端到端验证完成。

### 3. GitHub Actions 定时抓取（进阶，可选）

默认的 GitHub-hosted runner 不在你的 tailnet，且每次任务环境会重置；若要使用，需另行配置受限的 Tailscale 接入及安全持久化状态。推荐使用**单独的私有仓库**和一台常开、可信的 Linux self-hosted runner（不要把有内网访问权限的 runner 挂到公开仓库）。

1. 在私人仓库中复制本项目代码；**Settings → Actions → Runners → New self-hosted runner**，按 GitHub 页面提示安装并注册 Linux runner。给它专用标签 `parcel-sms`。
2. 在 runner 机器安装 Python 3、curl、Tailscale，确认能访问手机的私有 HTTPS 地址。
3. 使用 runner 的运行账号在仓库外创建私有目录，例如 `$HOME/.config/parcel-pickup`（权限 700），按上一步创建 `config.env` 和密钥文件（权限 600），`SMS_STATE_DIR` 指向持久化的私有目录。
4. 在**私人仓库**创建 `.github/workflows/sms-poll.yml`。如下示例默认北京时间 08:30–21:00 每 30 分钟抓取一次，也可手动运行。

   ```yaml
   name: Poll pickup SMS

   on:
     schedule:
       - cron: '30 0-12 * * *'
       - cron: '0 1-13 * * *'
     workflow_dispatch:

   permissions:
     contents: read

   concurrency:
     group: parcel-sms-poll
     cancel-in-progress: false

   jobs:
     poll:
       runs-on: [self-hosted, linux, parcel-sms]
       timeout-minutes: 5
       steps:
         - uses: actions/checkout@v4
         - name: Poll privately
           shell: bash
           run: |
             set -euo pipefail
             umask 077
             cd components/android-sms
             set -a
             source "$HOME/.config/parcel-pickup/config.env"
             set +a
             mkdir -p "$SMS_STATE_DIR"
             result="$SMS_STATE_DIR/last-poll.json"
             PYTHONPATH=src python3 -m parcel_pickup_sms > "$result"
             python3 - "$result" <<'PYCODE'
             import json, sys
             with open(sys.argv[1]) as f:
                 data = json.load(f)
             if "error" in data:
                 print("SMS query failed; coverage unknown.")
                 sys.exit(1)
             print("SMS query succeeded.")
             PYCODE
   ```

5. 在 **Actions → Poll pickup SMS → Run workflow** 手动运行，确认任务通过，并在 runner 上检查私有 JSON 文件。再发送测试短信、验证真实取件短信被抓到。
6. 将 JSON 中的 `new` 数组接入自己的清单或通知程序（本仓库没有现成通知或同步后端）。每次抓取会覆盖 last-poll.json；需要可靠的导入/通知时，应在同一轮及时消费结果，并自行实现失败重试与持久队列。

GitHub Actions 的定时任务可能延迟，runner 关机或手机离线则无法抓取；不要将轮询间隔当作最大送达时延。示例刻意不把短信、取件码、错误详情或私有状态打印到 Actions 日志，也不上传 Artifact 或提交回 GitHub。

更多说明：[组件 README](components/android-sms/README.md) · [定时抓取](components/android-sms/docs/scheduling.md) · [GitHub 自托管 runner 指南](https://docs.github.com/en/actions/how-tos/manage-runners/self-hosted-runners/add-runners) · [Actions 安全说明](https://docs.github.com/en/actions/reference/security/secure-use)。

### 4. 运行单元测试

```bash
cd components/android-sms
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

仅验证短信解析规则，不需要手机、真实短信或密钥。

## 组成

| 文件 | 说明 |
| --- | --- |
| `app/index.html` | 完整单文件应用（含主题） |
| `SKILL.md` | 完整技能说明：界面、录入解析、货架指南、短信轮询与排障 |
| `components/android-sms/` | 可选附加组件：安卓取件码自动抓取（解析器、客户端、测试、搭建文档） |

## 隐私

- 短信查询接口能看到手机全部短信；组件只解析取件相关短信，无关短信永不输出。
- 签名密钥只存本地文件（权限 600），不要提交仓库，不要贴进聊天。
- 仓库里不要放真实取件码、店铺照片、设备名或内网地址。
