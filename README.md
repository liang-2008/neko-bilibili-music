# B站音源点歌 · bilibili_music

> 给 N.E.K.O 一个能用的 B 站音源：说歌名，自动搜索、提取音频、缓存并播放。

![Platform](https://img.shields.io/badge/platform-Windows-blue)
![N.E.K.O](https://img.shields.io/badge/N.E.K.O-plugin-ff69b4)
![Python](https://img.shields.io/badge/python-3.11-3776AB)
![License](https://img.shields.io/badge/license-MIT-green)

N.E.K.O 自带的点歌台经常因为版权、会员或曲库限制搜不到歌、放不出来。这个插件把音源换成 **B 站公开视频**：用户说“点一首晴天”，插件会搜索 B 站、用 yt-dlp 提取最佳音频、下载到本地，再通过 N.E.K.O 原生播放协议交给播放器。

> 仅用于个人学习与交流。请遵守 B 站用户协议与版权规定，不要用于商业传播或重新分发音频。

---

## 功能

- 🎵 **聊天点歌**：对角色说歌名即可，无需打开额外窗口。
- 🔍 **B 站搜索**：取搜索结果的第一个视频，支持“歌名 歌手”提高准确率。
- 🎧 **最佳音频**：yt-dlp 优先选择纯音频 m4a，跳过 m3u8。
- 💾 **本地缓存**：音频下载到 `static/audio/`，同一首歌再次点播直接复用。
- 🚫 **绕开直链 403**：带 B 站 Referer 下载，不依赖 B 站 CDN 的浏览器直链。
- 📦 **依赖随插件发布**：`requests`、`yt-dlp` 在 `pyproject.toml` 中声明，由官方插件工具同步到 `vendor/`。
- 🛡️ **友好报错**：搜不到、超时、风控、yt-dlp 解析失败都有中文提示。
- 🍪 **可选 Cookies**：B 站风控严格时，可放入浏览器导出的 cookies。

## 环境要求

| 项目 | 要求 |
| --- | --- |
| 系统 | Windows 10 / 11（当前实测环境） |
| N.E.K.O | 支持插件 SDK `>=0.1.0,<0.3.0` 的桌面版 / Steam 版，内置 Python 3.11 |
| 网络 | 能访问 B 站与 PyPI（仅开发时同步依赖需要 PyPI） |

> 不需要系统 Python，也不需要手动 `pip install`。插件依赖由 `pyproject.toml` 声明，由 N.E.K.O 的插件工具安装或随发布包提供。

---

## 安装

### 从插件市场安装

在 N.E.K.O 的插件管理器或插件市场里搜索 **B站音源点歌**，安装后打开插件卡片上的开关。

### 本地导入

在**开发者中心 > 插件工坊**里导入或打开插件项目，再用插件管理器加载。发布和分享用的安装包是 `.neko-plugin`，不是普通 zip。

### 从源码运行

插件需要一份 N.E.K.O 源码检出（`neko-plugin` 命令在源码里）：

```bash
git clone --filter=blob:none https://github.com/Project-N-E-K-O/N.E.K.O.git
cd N.E.K.O
uv sync
```

然后在 N.E.K.O 源码目录里按插件路径运行：

```bash
uv run neko-plugin check <插件目录>
uv run neko-plugin sync <插件目录> --clean
uv run neko-plugin precheck <插件目录>
```

`precheck` 会依次跑 lint、依赖同步、测试和打包检查。首次开发需要先执行 `uv sync`。

---

## 使用

对角色说：

- “点一首晴天”
- “我想听周杰伦的稻香”
- “播放《花海》”

建议写成 **“歌名 歌手”**，搜索结果会更准。

---

## 依赖与权限

插件在 `pyproject.toml` 里声明运行时依赖：

```toml
[project]
name = "bilibili_music"
version = "1.0.0"
dependencies = [
    "requests==2.34.2",
    "yt-dlp==2026.10.26",
]
```

权限写在 `plugin.toml` 的 `[permissions.require]` 中：

| 权限 | 用途 |
| --- | --- |
| `system.network:connect` | 搜索 B 站、下载音频 |
| `system.process:spawn` | yt-dlp Python 接口不可用时调用命令行兜底 |
| `system.env:read` | 读取 N.E.K.O 本地插件服务器端口 |
| `plugin_sdk.main_agent.messages:push` | 把歌曲交给 N.E.K.O 播放器播放 |

插件只在自己的目录（`static/audio/`、`data`）写缓存，不需要额外的文件写入权限。

---

## 为什么不用 N.E.K.O 的 /api/music/proxy

B 站音频 CDN 会校验 `Referer: https://www.bilibili.com/`，而 N.E.K.O 的媒体代理只放行固定域名。实际测试中：

- yt-dlp 返回的音频经常在 `*.mcdn.bilivideo.cn`；
- `bilivideo.cn` 不在代理白名单里，代理会返回 403；
- 浏览器直接播 B 站直链也会因为 Referer 被 403。

所以插件改成：

1. 带 B 站 Referer 下载音频；
2. 存到插件自己的 `static/audio/`；
3. 用本地静态 URL 播放。

本地 URL 形如：

```text
http://127.0.0.1:48916/plugin/bilibili_music/ui/audio/BV1xxxxxxxxx.m4a
```

支持 HTTP Range，播放器可以拖动进度条。

---

## 播放协议

插件发送两条 N.E.K.O 原生消息，和内置 `music_pusher` 插件一致：

### 1. `music_allowlist_add`

```json
{
  "domains": ["127.0.0.1", "localhost", "::1"],
  "http_urls": ["http://127.0.0.1:48916/plugin/bilibili_music/ui/audio/xxx.m4a"],
  "event_id": "bili_music_xxx"
}
```

把本地播放地址加入前端白名单。

### 2. `music_play_url`

```json
{
  "url": "http://127.0.0.1:48916/plugin/bilibili_music/ui/audio/xxx.m4a",
  "name": "晴天",
  "artist": "周杰伦",
  "event_id": "bili_music_xxx"
}
```

前端收到后调用音乐播放器播放本地文件。

---

## 工作流程

```text
用户在聊天里点歌
        │
        ▼
B 站搜索接口（requests + UA/Referer/Cookie）
        │
        ▼
取第一条视频的 bvid
        │
        ▼
yt-dlp 解析 bestaudio（优先 m4a）
        │
        ▼
带 Referer 下载到 static/audio/<bvid>.m4a
        │
        ▼
music_allowlist_add + music_play_url
        │
        ▼
N.E.K.O 前端播放器播放
```

---

## 项目结构

```text
bilibili_music/
├── __init__.py            # 插件本体：搜索、解析、下载、推送
├── plugin.toml            # N.E.K.O 插件清单与权限声明
├── config.example.toml    # 新用户的初始运行设置
├── pyproject.toml         # Python 依赖
├── README.md
├── LICENSE
├── static/
│   ├── index.html         # 静态入口
│   └── audio/             # 下载缓存（不提交）
├── tests/
│   ├── test_bilibili_music.py
│   └── test_smoke.py
├── .github/workflows/     # Verify / Release 工作流
├── .vscode/
├── AGENTS.md
├── CLAUDE.md
├── ruff.toml
├── .gitignore
└── vendor/                # 依赖（同步生成，不提交）
```

`vendor/` 和 `static/audio/` 已在 `.gitignore` 中排除，不会提交到 GitHub。

---

## 可选：B 站 Cookies

B 站风控严格时，搜索或解析可能失败。可以把浏览器导出的 cookies 放到插件的
**数据目录**，文件名：

```text
bilibili_cookies.txt
```

支持两种格式：

- Netscape `cookies.txt`（浏览器扩展导出）；
- 一行纯文本：

```text
SESSDATA=xxxx; bili_jct=xxxx; buvid3=xxxx
```

插件会用它做搜索请求、传给 yt-dlp，并在下载音频时带上。

⚠️ Cookies 等同于账号凭证，不要发给别人，也不要提交到 GitHub。

---

## 缓存

- 下载目录：`static/audio/`
- 文件名：`<bvid>.m4a`
- 同一首歌重复点播会直接复用缓存。
- 想清理就删除 `static/audio/` 下的文件，下次点歌会重新下载。
- 音频文件较大时（单首几 MB 到十几 MB），请留意磁盘空间。

---

## 常见问题

### 启动报 `start_plugin failed`，插件日志为空

插件可能没有从正确的目录加载。优先在**插件工坊**或插件管理器里添加项目/导入 `.neko-plugin`，让 N.E.K.O 自己管理加载路径。

### 报 `ModuleNotFoundError: No module named 'requests'` / `yt_dlp`

依赖没有同步到插件目录。开发时在 N.E.K.O 源码目录运行：

```bash
uv run neko-plugin sync <插件目录> --clean
```

然后重载插件。市场安装版请重新安装或更新插件。

### B 站返回 412 / -352

触发风控。等几分钟再试，或按上面的方法放 cookies。

### 搜索超时 / 连不上 B 站

检查系统代理、DNS 和网络。插件搜索超时是连接 6 秒、读取 15 秒。

### 歌找到了但没声音

按顺序检查：

1. 插件日志里有没有 `下载音频` 和 `音频下载完成`；
2. `static/audio/` 下有没有对应的 `.m4a`；
3. 访问 `http://127.0.0.1:48916/plugin/bilibili_music/ui/audio/<文件名>.m4a` 是否能播放；
4. N.E.K.O 日志里是否有 `music_play_url broadcasted`；
5. 前端音乐播放器是否被其他窗口占用。

### 为什么只取第一首？

当前版本刻意保持简单：搜索第一条视频，不提供候选列表。如果第一首不符合预期，可以在点歌时加上歌手名，或后续扩展成多候选选择。

### 支持网易云 / QQ 音乐吗？

不支持。这个插件只做 B 站音源。

---

## 兼容性

- 当前在 **Windows + Steam 版 N.E.K.O（Python 3.11 运行时）** 实测通过。
- Linux / macOS 未测试。
- N.E.K.O 更新后如果播放协议变化，可能需要同步调整 `music_play_url` / `music_allowlist_add` 的字段。
- 需要更新 yt-dlp 时，改 `pyproject.toml` 里的固定版本，再运行 `uv run neko-plugin sync <插件目录> --clean`。

---

## 免责声明

- 本项目仅用于个人学习、研究与自用娱乐。
- 音频版权归 B 站视频作者及版权方所有，本项目不存储、不分发任何音源。
- 请遵守 B 站用户协议、N.E.K.O 使用条款以及当地法律法规。
- 因使用本插件产生的版权、账号或网络问题，由使用者自行承担。
- 本项目与 N.E.K.O 官方、哔哩哔哩官方均无隶属关系。

---

## 致谢

- [N.E.K.O](https://github.com/Project-N-E-K-O/N.E.K.O)：插件 SDK 与播放器协议
- [yt-dlp](https://github.com/yt-dlp/yt-dlp)：音频流解析
- [requests](https://github.com/psf/requests)：HTTP 请求
- 内置 `music_pusher` 插件：`music_play_url` / `music_allowlist_add` 协议参考

---

## 更新记录

### v1.0.0

- 初始版本：B 站搜索、yt-dlp 音频解析、本地缓存、N.E.K.O 原生播放协议。
- 已按 N.E.K.O 官方插件 CLI 发布结构整理：`pyproject.toml` 声明依赖、`vendor/` 随发布构建、权限声明、测试和 GitHub Actions。

---

## License

本项目采用 [MIT License](LICENSE)。

Copyright (c) 2026 bilibili_music contributors
