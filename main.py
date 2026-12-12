"""搜图与发图：让机器人能上网找图，并把图发给用户。"""
import html
import io
import json
import os
import re
import time
import urllib.parse
import urllib.request

from astrbot.api import logger
from astrbot.api.event import AstrMessageEvent, filter
from astrbot.api.star import Context, Star, register

UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0 Safari/537.36"
)
DOWNLOAD_DIR = ""  # 留空则使用插件数据目录下的 images/
MAX_BYTES = 12 * 1024 * 1024


def _get(url: str, timeout: int = 20) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "zh-CN,zh;q=0.9"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def _bing_images(query: str, count: int) -> list[dict]:
    url = (
        "https://www.bing.com/images/search?q="
        + urllib.parse.quote(query)
        + "&form=HDRSC2&first=1&tsc=ImageBasicHover"
    )
    page = _get(url).decode("utf-8", "replace")
    items = []
    seen = set()
    for m in re.finditer(r'murl&quot;:&quot;(https?://[^&]+?)&quot;', page):
        link = html.unescape(m.group(1))
        if link in seen:
            continue
        seen.add(link)
        items.append({"url": link})
        if len(items) >= count:
            break
    if not items:
        for m in re.finditer(r'"murl":"(https?://[^"]+)"', page):
            link = m.group(1)
            if link in seen:
                continue
            seen.add(link)
            items.append({"url": link})
            if len(items) >= count:
                break
    return items


@register("astrbot_plugin_image_sender", "DSH", "搜图与发图", "1.0.0")
class ImageSenderPlugin(Star):
    def __init__(self, context: Context, config=None) -> None:
        super().__init__(context)
        self.config = config or {}

    @filter.llm_tool(name="search_images")
    async def search_images(self, event: AstrMessageEvent, query: str, count: int = 3) -> str:
        """在网上搜索图片，返回图片直链。找到之后用 send_picture 把图发给用户。

        Args:
            query (str): 想找的图片内容，中文即可，例如「Minecraft 城堡 建筑」。
            count (int): 返回几张，默认 3，最多 8。
        """
        q = (query or "").strip()
        if not q:
            return "搜索词为空。"
        n = max(1, min(int(count or 3), 8))
        try:
            items = _bing_images(q, n)
        except Exception as exc:  # noqa: BLE001
            return f"搜图失败：{exc}"
        if not items:
            return "没找到图片，换个关键词试试。"
        lines = [f"找到 {len(items)} 张图：" ]
        for i, it in enumerate(items, 1):
            lines.append(f"{i}. {it['url']}")
        lines.append("把想发的链接交给 send_picture 就能发出去。")
        return "\n".join(lines)

    @filter.llm_tool(name="send_picture")
    async def send_picture(self, event: AstrMessageEvent, source: str, caption: str = "") -> str:
        """把一张图片发给用户。source 可以是图片网址，也可以是本机文件路径。

        Args:
            source (str): 图片网址（http/https 开头）或本机绝对路径。
            caption (str): 附在图片后面的一句话，可留空。
        """
        from astrbot.api.message_components import Image, Plain
        from astrbot.core.message.message_event_result import MessageChain

        src = (source or "").strip()
        if not src:
            return "没有给图片地址。"
        local_path = src
        if src.lower().startswith(("http://", "https://")):
            try:
                data = _get(src, timeout=30)
                if len(data) > MAX_BYTES:
                    return "图片太大（超过 12MB），换一张吧。"
                ext = os.path.splitext(urllib.parse.urlparse(src).path)[1].lower()
                if ext not in {".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp"}:
                    head = data[:12]
                    if head.startswith(b"\x89PNG"):
                        ext = ".png"
                    elif head.startswith(b"\xff\xd8"):
                        ext = ".jpg"
                    elif head.startswith(b"GIF8"):
                        ext = ".gif"
                    elif head[:4] == b"RIFF":
                        ext = ".webp"
                    else:
                        ext = ".png"
                target_dir = DOWNLOAD_DIR
                if not target_dir:
                    try:
                        from astrbot.api.star import StarTools

                        target_dir = str(StarTools.get_data_dir("astrbot_plugin_image_sender") / "images")
                    except Exception:
                        target_dir = os.path.join(os.getcwd(), "images")
                os.makedirs(target_dir, exist_ok=True)
                local_path = os.path.join(target_dir, f"img_{int(time.time()*1000)}{ext}")
                with open(local_path, "wb") as fh:
                    fh.write(data)
            except Exception as exc:  # noqa: BLE001
                logger.warning(f"[ImageSender] 下载失败: {exc}")
                return f"图片下载失败：{exc}"
        if not os.path.isfile(local_path):
            return f"找不到这个文件：{local_path}"
        components = [Image.fromFileSystem(local_path)]
        if caption:
            components.append(Plain(caption))
        try:
            await event.send(MessageChain(components))
        except Exception as exc:  # noqa: BLE001
            logger.warning(f"[ImageSender] 发送失败: {exc}")
            return f"发送失败：{exc}"
        return "图片已经发出去了。"

    async def terminate(self) -> None:
        return None
