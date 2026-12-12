# astrbot_plugin_image_sender

给 AstrBot 加一双会搜图、会发图的手。

![AstrBot](https://img.shields.io/badge/AstrBot-%3E%3D4.17.0-blue)
![Python](https://img.shields.io/badge/Python-3.10%2B-yellow)
![License](https://img.shields.io/badge/License-MIT-green)

## 这是什么

一个很小的 AstrBot 插件，提供两个大模型可以直接调用的工具：

- `search_images`：必应图片搜索，返回图片直链
- `send_picture`：把图片发到聊天里，支持网址和本机路径

装上之后，用户说「找一张 Minecraft 城堡的图发给我」，机器人就能自己搜、自己挑、自己发，不需要额外配置任何 API key。

## 功能特性

- 无需 API key，走必应图片搜索页解析直链
- 自动下载、自动按文件头识别格式（PNG/JPEG/GIF/WebP/BMP）
- 超过 12MB 的图片直接拒收，避免撑爆聊天
- 支持本机绝对路径，方便把服务器截图、生成图直接发出去
- 下载目录自动创建，默认落在插件数据目录下，不污染工作目录
- 只依赖 Python 标准库和 AstrBot 自带组件

## 工具说明

### search_images

在网上搜索图片，返回图片直链。

| 参数 | 类型 | 必填 | 默认 | 说明 |
|---|---|---|---|---|
| query | str | 是 | 无 | 搜索词，中文即可，例如「Minecraft 城堡 建筑」 |
| count | int | 否 | 3 | 返回几张，范围 1 到 8 |

返回示例：

```
找到 3 张图：
1. https://example.com/a.jpg
2. https://example.com/b.png
3. https://example.com/c.webp
把想发的链接交给 send_picture 就能发出去。
```

### send_picture

把一张图片发给用户。

| 参数 | 类型 | 必填 | 默认 | 说明 |
|---|---|---|---|---|
| source | str | 是 | 无 | 图片网址（http/https）或本机绝对路径 |
| caption | str | 否 | 空 | 附在图片后面的一句话 |

返回示例：

```
图片已经发出去了。
```

## 安装

1. 把整个目录放进 AstrBot 的 `data/plugins/` 下
2. 重启 AstrBot
3. 在日志里看到 `Added llm tool: search_images` 和 `Added llm tool: send_picture` 就是装好了

不需要装依赖，也不需要改配置，开箱即用。

## 使用示例

用户：帮我找一张 Minecraft 城堡的图片发给我

机器人：
1. 调用 `search_images`，query 是「Minecraft 城堡 建筑」，count 是 3
2. 从返回的直链里挑一张合适的
3. 调用 `send_picture`，把图发出去
4. 回一句「图片已经发给你啦」

## 配置

没有必填配置项。如果想固定下载目录，改 `main.py` 里的这一行：

```python
DOWNLOAD_DIR = ""  # 留空则使用插件数据目录下的 images/
```

填绝对路径即可，例如 `D:\images`。

## 目录结构

```
astrbot_plugin_image_sender/
├── main.py            # 插件本体，两个工具都在这里
├── metadata.yaml      # 插件元信息
├── README.md
├── LICENSE
└── .gitignore
```

下载的图片默认落在：

```
AstrBot/data/plugin_data/astrbot_plugin_image_sender/images/
```

## 常见问题

### 搜不到图

必应图片页的结构偶尔会变。如果 `search_images` 一直返回「没找到图片」，先确认机器能不能直连 `www.bing.com`，再确认返回的 HTML 里还有没有 `murl` 字段。

### 下载失败

`send_picture` 对网址的下载超时是 30 秒。图片站点慢或者需要 Referer 时会失败，换一张或换成本机路径。

### 图片发出去是空的

少数站点返回的是防盗链占位图。插件只负责下载和发送，不校验内容，这类图需要换源。

## 说明

搜索和下载都直接访问公开网页，请自行遵守图片来源的版权要求，以及所在聊天平台的图片规则。

## 开发

插件只依赖 `astrbot.api`，没有第三方包。改完代码重启 AstrBot 即可生效。

## License

MIT，见 [LICENSE](LICENSE)。
