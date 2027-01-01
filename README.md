# 灵异复苏·转盘人生

以《神秘复苏》为世界观底本的非官方同人互动转盘游戏。每个盘面的结果决定下一盘走什么路线，抽完一条命格后再进入结局。Android APK 与离线单页网页共用同一份游戏逻辑。

<p align="center">
  <img src="docs/screenshots/cover.png" width="30%" alt="封面">
  <img src="docs/screenshots/game.png" width="30%" alt="命运轮盘">
  <img src="docs/screenshots/about.png" width="30%" alt="关于">
</p>

## 版本

- 当前版本：v0.12（versionCode 12）
- 包名：`com.lingyifusu.wheel`
- 最低系统：Android 6.0（API 23）
- 目标系统：Android 10（API 29）
- APK 不申请 INTERNET 权限；游戏数据只存本机 `localStorage`
- 开发者：ASDYYU ｜ QQ 3757143524

## 玩法

- 三条路线：普通人、厉鬼、驭鬼者；每个盘面按上一盘的结果展开，最后给出命格与生存天数。
- 驭鬼者路线：抽完「降临地点」后，下一盘立即抽「驾驭的厉鬼」，不再拖到后面的盘面。
- 图鉴、存档、战绩、鬼录四个页签；支持自动存档、封存档案、复制命格。
- Miuix 风格暗色界面；底部五项导航：神秘复苏、3 个预留转盘位、主页。
- 主页/关于页含开发者信息、版本号、词条圆点、世界设定、BGM 开关、减少动效开关与重置。
- 完整版 BGM 随包提供，离线可播放。

## 下载与安装

- [GitHub Releases](https://github.com/ASDYYU/LingyiWheel/releases) 提供 `LingyiWheel-v0.12.apk` 与对应完整源码包 `LingyiWheel-v0.12-source.zip`。GitHub Release 的资源名不支持中文字符，APK 下载后的内容与本地 `灵异复苏·转盘人生-v0.12.apk` 相同。
- 安装 APK：把安装包发到手机，用文件管理器打开，按提示允许安装未知来源应用；也可以使用 `adb install -r LingyiWheel-v0.12.apk`。
- 后续升级请使用同一签名；换了签名需要先卸载旧版本。
- 网页版：下载仓库后打开 `source/index.v0.12.html`，并保证同目录存在 `source/bgm.m4a` 与 `source/icon.png`。页面不需要网络，也可以把这三个文件放到本地静态服务器上打开。

## 项目结构

```text
.
├── LICENSE                      GNU GPL v3.0 完整许可
├── README.md
├── THIRD-PARTY-NOTICES.md       同人、素材与构建工具声明
├── build-apk.sh                 APK 构建、对齐与签名脚本
├── docs/screenshots/            页面截图
└── source/
    ├── base.html                页面底稿
    ├── pretty.js                游戏逻辑与数据源文件
    ├── pretty.min.js            压缩后的游戏逻辑（构建时使用）
    ├── game.min.js              压缩后的 APK 全局入口
    ├── miuix.css                Miuix 风格界面样式
    ├── miuix.js                 界面层的开关、导航与 About 逻辑
    ├── chrome.html              封面、世界设定、底部导航、关于页
    ├── build.py                 生成网页单文件、APK 外部资源版与 game.js
    ├── requirements.txt         Python 构建依赖（zopfli）
    ├── index.v0.12.html         生成的网页单文件
    ├── apk-index.html           生成的 APK assets 页面
    ├── game.js                  生成的 APK assets 游戏脚本
    ├── icon.png / icon-source.webp / icon/
    ├── bgm.m4a                  网页与 APK 共用的完整背景音乐
    └── apk/                     AndroidManifest、Java 源码、资源与 assets
```

## 构建

### 环境

- Python 3 与 `zopfli`：`python3 -m pip install -r source/requirements.txt`
- Android 构建工具：`aapt2`、`zipalign`、`apksigner`、`zip`、JDK（`javac`/`java`）
- `android.jar`（API 23）与 R8/D8 的 jar
- 可选：Node.js 与 `npx terser`，仅在重新压缩 JavaScript 时需要

### 生成网页与 APK 资源

```bash
cd source
python3 build.py
```

该命令读取 `base.html`、`pretty.min.js`、`miuix.css`、`miuix.js`、`chrome.html`、`game.min.js`，生成 `index.v0.12.html`、`apk-index.html` 与 `game.js`。`source/apk/assets/` 中的对应文件由 `build-apk.sh` 自动同步。

如果要重新生成压缩脚本：

```bash
cd source
npx terser pretty.js -c -m -o pretty.min.js
sed 's/^const CORE =/window.CORE =/' pretty.js > /tmp/lingyi-game.js
npx terser /tmp/lingyi-game.js -c -m -o game.min.js
python3 build.py
```

### 构建 Android APK

签名密钥不包含在仓库中，请准备自己的 keystore，然后按环境覆盖工具路径：

```bash
export ANDROID_JAR=/usr/lib/android-sdk/platforms/android-23/android.jar
export D8_JAR=/path/to/r8.jar
export KS_PASS='你的 keystore 密码'
export KEY_PASS="$KS_PASS"
./build-apk.sh
```

可用 `AAPT2`、`ZIPALIGN`、`APKSIGNER`、`KEYSTORE`、`KEY_ALIAS`、`VERSION_NAME`、`VERSION_CODE`、`OUT_DIR` 覆盖默认值。默认输出到 `dist/灵异复苏·转盘人生-v0.12.apk`；脚本结束时会运行 `apksigner verify` 与 `zipalign -c 4`。

## 已验证

- 单文件版与 APK 外部资源版在 jsdom 中加载无 JavaScript 错误。
- 底部五项导航、3 个禁用预留位、日志四页签、世界设定、关于页、开发者信息、22 个词条、BGM 与减少动效开关、重置二次确认均已测试。
- 完整对局可走到结局并复制命格；驭鬼者盘面顺序断言通过：`place` 之后紧接 `ghost`，界面显示「第6盘 · 你驾驭的厉鬼」。
- 封面点击后 `gate` 的计算样式从 `flex` 变为 `none`。
- 无头 Chromium 检查了封面、轮盘和关于页排版。
- APK 通过 apksigner v1/v2/v3、zipalign 4 字节对齐、无 INTERNET 权限检查；包内页面、脚本、图标与源文件一致，音频 sha256 与源文件一致。
- 当前环境没有 adb 设备，真实 Android WebView 安装后的图标、BGM、存档仍需真机确认。

## 许可证

- 本项目程序代码与构建脚本采用 **GNU General Public License v3.0（GPL-3.0-only）**。
- Copyright (C) 2026 ASDYYU。
- 完整许可条款见 [LICENSE](LICENSE)。按照 GPLv3，分发修改版或二进制时须同时提供完整对应源码，并保留许可证与版权声明。
- 本仓库的 `source/` 与 Release 中的 `LingyiWheel-v0.12-source.zip` 是对应源码；`source/apk/` 与 APK assets 对应安装包内的程序。
- APK 的 `assets/` 中也随附 `LICENSE` 与 `THIRD-PARTY-NOTICES.md`，离线安装包同样带有许可证与第三方声明。

## 同人与素材声明

- 《神秘复苏》的小说设定、人物、世界观及相关名称，权利归原作者、出版方或其他权利人所有；本项目是非官方同人二创，与原作者及出版方没有关联，也没有获得官方授权。
- 图标与背景音乐由项目作者提供，其权利归原权利人所有，不因本项目的 GPLv3 代码许可而改变。
- 构建时使用的 zopfli、Terser、Android SDK Build-Tools 等工具不随仓库分发，其许可与更多说明见 [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md)。
- 如权利人认为某个素材或名称使用不当，请通过仓库 Issue 联系，我们会调整或移除相应内容。
