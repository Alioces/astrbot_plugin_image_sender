# astrbot_plugin_image_sender

让 AstrBot 能上网搜图，并把图片直接发到聊天里。

## 功能

- `search_images`：必应图片搜索，返回图片直链，默认 3 张，最多 8 张。
- `send_picture`：把图片发给用户，支持网址和本机路径，自动下载、识别格式，超过 12MB 拒收。

## 安装

把本目录放进 AstrBot 的 `data/plugins/` 下，重启 AstrBot 即可。无需额外依赖，只用标准库。

## 使用

直接对机器人说「找一张 Minecraft 城堡的图发给我」，它会先搜再发。

## 配置

没有必填配置。下载目录默认落在插件数据目录的 `images/` 下；如果想固定到别处，把 `main.py` 里的 `DOWNLOAD_DIR` 改成绝对路径。

## 说明

搜索走必应图片页，解析其中的图片直链，不依赖任何 API key。请自行遵守图片版权与所在平台的规则。
