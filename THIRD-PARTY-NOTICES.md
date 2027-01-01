# 第三方与素材声明

本文件是《灵异复苏·转盘人生》的第三方组件与素材声明，与根目录 `LICENSE` 一起阅读。

## 1. 本项目代码

- 项目：灵异复苏·转盘人生（LingyiWheel）
- 作者：ASDYYU / QQ 3757143524
- 程序代码与构建脚本：GNU General Public License v3.0（GPL-3.0-only）
- 完整许可条款：见根目录 `LICENSE`

GPLv3 的授权范围只覆盖项目作者有权许可的程序代码、构建脚本和文档。下文的第三方内容不因此被重新授权。

## 2. 同人题材与文本

- 《神秘复苏》的小说设定、人物、世界观及相关名称，其权利归原作者、出版方或其他权利人所有。
- 本项目是以《神秘复苏》为底的非官方同人二创，与原作者、出版方及任何官方机构没有关联，也没有获得官方授权或认可。
- 项目不包含原著小说全文；游戏中的盘面设定、词条与文案是依据原著设定重新组织的同人创作。
- 若权利人认为本项目中的相关名称或设定使用不当，可通过本仓库 Issue 联系，我们会调整或移除相应内容。

## 3. 图标与背景音乐

- `source/icon-source.webp`、`source/icon.png`、`source/icon/` 与 APK 内图标：由项目作者提供的素材。
- `source/bgm.m4a`、`source/apk/assets/bgm.m4a`（以及交付目录中的 `bgm.m4a`）：由项目作者提供的背景音乐。
- 这两类素材的权利归原权利人所有，不因本仓库采用 GPLv3 而改变；随项目一并分发仅用于让本应用正常运行。
- 如这些素材并非你所有，或你不希望其随开源仓库/Release 分发，请在上传前替换或移除，并同步更新本声明。

## 4. 运行时依赖（不随仓库分发）

- Android System WebView / Chromium：APK 使用系统 WebView 显示本地页面；WebView 及其组件遵循 Android 随附的许可。

## 5. 构建时使用的工具（不随仓库分发）

这些工具只在构建或验证时使用，不属于应用运行时依赖，也不包含在本仓库的源代码包中。

| 工具 | 用途 | 许可 / 说明 |
| --- | --- | --- |
| zopfli（Python 包） | 压缩内嵌脚本 | Apache License 2.0 |
| Terser | 压缩前端 JavaScript（可选，用于重新生成 `.min.js`） | BSD 2-Clause |
| Android SDK Build-Tools（aapt2、zipalign、apksigner） | 资源、对齐、签名 | Android Open Source Project，Apache License 2.0 |
| Android SDK Platform `android.jar` | 编译 Java 的资源与接口引用（API 23） | Android Open Source Project，Apache License 2.0 |
| R8 / D8 | 把 class 转为 dex | R8 项目，BSD 3-Clause |
| OpenJDK | 编译 Java、运行 D8 | GPLv2 with Classpath Exception |
| Node.js / npx | 仅在重新运行 Terser 时需要 | Node.js 采用 MIT 许可 |

## 6. 设计参考

- 界面视觉采用 Miuix 风格的深色设计；本仓库的页面结构、CSS 与交互脚本为本项目自行实现，不包含 Miuix 项目的源码或素材。Miuix 名称及相关设计归其作者所有。
