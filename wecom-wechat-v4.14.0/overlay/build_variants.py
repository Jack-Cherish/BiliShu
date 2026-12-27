#!/usr/bin/env python3
"""Build Enterprise WeChat and WeChat skins from the published desk-shell bundles."""

from __future__ import annotations

import argparse
import re
from pathlib import Path
from urllib.parse import quote


ROOT = Path(__file__).resolve().parent
VERSION = "4.14.0"

BASES = {
    "bili": {
        "source": "biliding.user.js",
        "site": "B站",
        "prefix": "Bili",
        "namespace": "bili",
        "header": "BiliDing",
        "description": "将 B 站首页、分区、搜索、视频与评论显示为{label}聊天界面。",
    },
    "red": {
        "source": "redding.user.js",
        "site": "小红书",
        "prefix": "Red",
        "namespace": "red",
        "header": "RedDing",
        "description": "将小红书显示为{label}聊天界面，保留原站播放器与评论输入。",
    },
    "dou": {
        "source": "douding.user.js",
        "site": "抖音",
        "prefix": "Dou",
        "namespace": "dou",
        "header": "DouDing",
        "description": "将抖音显示为{label}聊天界面，保留原站播放器与评论输入。",
    },
}

THEMES = {
    "wecom": {
        "css": ROOT / "theme-wecom.css",
        "suffix": "wecom",
        "brand": "WeCom",
        "label": "企业微信",
        "org": "我的企业",
        "letter": "企",
        "accent": "#2F7CF6",
        "navigation": "[['ai','智能助理'],['messages','消息'],['meetings','会议'],['audio','智能纪要'],['calendar','日程'],['docs','微文档'],['table','智能表格'],['workbench','工作台'],['contacts','通讯录'],['tasks','待办'],['more','更多']]",
        "logo": (
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
            '<rect width="64" height="64" rx="14" fill="#2F7CF6"/>'
            '<path d="M16 18h24c7 0 12 5 12 12v5c0 7-5 12-12 12H29l-11 8 2.2-8H16c-7 0-12-5-12-12v-5c0-7 5-12 12-12Z" fill="#fff"/>'
            '<circle cx="22" cy="32" r="3" fill="#2F7CF6"/><circle cx="32" cy="32" r="3" fill="#2F7CF6"/><circle cx="42" cy="32" r="3" fill="#2F7CF6"/>'
            '<path d="M43 14c8 0 14 5 14 12 0 3-1.2 5.6-3.4 7.7V28c0-6.6-5.4-12-12-12h-7c2-2 5-2 8.4-2Z" fill="#9BC8FF"/>'
            "</svg>"
        ),
    },
    "wechat": {
        "css": ROOT / "theme-wechat.css",
        "suffix": "wechat",
        "brand": "WeChat",
        "label": "微信",
        "org": "微信",
        "letter": "微",
        "accent": "#07C160",
        "navigation": "[['ai','微信'],['messages','聊天'],['meetings','语音通话'],['audio','聊天记录'],['calendar','日程'],['docs','收藏'],['table','笔记'],['workbench','工作台'],['contacts','通讯录'],['tasks','文件传输助手'],['more','更多']]",
        "logo": (
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
            '<rect width="64" height="64" rx="14" fill="#07C160"/>'
            '<path d="M28 10C15.8 10 6 18.1 6 28.1c0 5.5 3.1 10.4 8 13.7l-2 7.2 8.2-4c2.5.7 5.1 1.1 7.8 1.1 12.2 0 22-8.1 22-18S40.2 10 28 10Z" fill="#fff"/>'
            '<path d="M47.5 27c-9.7 0-17.5 6.2-17.5 13.8S37.8 54.6 47.5 54.6c2.1 0 4.2-.3 6.1-.9l6.4 3.2-1.6-5.6c3.8-2.6 6.6-6.3 6.6-10.5C65 34.2 57.2 27 47.5 27Z" fill="#fff"/>'
            '<circle cx="19" cy="24" r="2.7" fill="#07C160"/><circle cx="36" cy="24" r="2.7" fill="#07C160"/>'
            '<circle cx="41" cy="38" r="2.1" fill="#07C160"/><circle cx="54" cy="38" r="2.1" fill="#07C160"/>'
            "</svg>"
        ),
    },
}

OLD_NAVIGATION = "[['ai','千问办公'],['messages','消息'],['meetings','会议'],['audio','AI 听记'],['calendar','日历'],['docs','文档'],['table','AI 表格'],['workbench','工作台'],['contacts','通讯录'],['tasks','待办'],['more','更多']]"
FINAL_SKIN_CSS_WRAPPER = (
    "skinCss=function(){return original.skinCss()+(usesSharedDesktop()?'\\n'"
    "+DING_STUDIO_CSS+'\\n'+DING_STUDIO_AVATAR_CSS+'\\n'+FEISHU_CSS:'');};"
)


def data_uri(svg: str) -> str:
    return "data:image/svg+xml," + quote(svg, safe="")


def replace_once(text: str, old: str, new: str, label: str) -> str:
    count = text.count(old)
    if count != 1:
        raise RuntimeError(f"{label}: expected 1 occurrence, found {count}")
    return text.replace(old, new, 1)


def brand_text(text: str, theme_id: str) -> str:
    if theme_id == "wecom":
        text = text.replace("钉钉文档", "微文档")
        text = text.replace("钉钉", "企业微信")
        text = text.replace("千问办公", "智能助理")
        text = text.replace("AI 听记", "智能纪要")
        text = text.replace("AI 表格", "智能表格")
    else:
        replacements = {
            "钉钉文档助理": "微信文件助手",
            "钉钉安全助理": "微信安全助手",
            "钉钉管理助手": "微信团队",
            "钉钉小秘书": "微信提醒",
            "钉钉运动": "微信运动",
            "钉钉客户端": "微信客户端",
            "真实钉钉账号": "真实微信账号",
            "钉钉文档": "微信文档",
            "钉钉": "微信",
        }
        for old, new in replacements.items():
            text = text.replace(old, new)
    return text


def apply_large_rewrites(text: str, base: dict, theme: dict, theme_id: str) -> str:
    prefix = base["prefix"]
    brand = theme["brand"]
    slug = f"{base['namespace']}{theme['suffix']}"
    script_name = f"{prefix}{brand}"
    label = theme["label"]

    text = text.replace("4.13.9", VERSION)
    text = text.replace("// @version      4.13.9", f"// @version      {VERSION}", 1)
    text = re.sub(
        r"// @name\s+.*",
        f"// @name         {script_name} · {base['site']}{label}皮肤",
        text,
        count=1,
    )
    text = re.sub(r"// @namespace\s+.*", f"// @namespace    {slug}.local", text, count=1)
    text = re.sub(
        r"// @description\s+.*",
        "// @description  " + base["description"].format(label=label),
        text,
        count=1,
    )

    text = replace_once(
        text,
        OLD_NAVIGATION,
        theme["navigation"],
        f"{script_name} navigation",
    )
    text = brand_text(text, theme_id)

    # Keep the maintained desktop runtime, but expose the new appearance name.
    text = replace_once(
        text,
        "return currentSkinId() === 'feishu' ? '飞书' : '" + label + "';",
        "return currentSkinId() === 'feishu' ? '飞书' : '" + label + "';",
        f"{script_name} appearance name",
    )

    if prefix == "Bili":
        # Patch the DingTalk palette metadata used by titles, favicons and fallback chrome.
        text = re.sub(
            r'(dingtalk:\s*\{\s*label:\s*")[^"]+("\s*,\s*orgName:\s*")[^"]+("\s*,\s*letter:\s*")[^"]+("\s*,\s*railWidth:)',
            rf"\g<1>{label}\g<2>{theme['org']}\g<3>{theme['letter']}\g<4>",
            text,
            count=1,
        )
    text = text.replace("#1A87FF", theme["accent"])
    text = text.replace("#1a87ff", theme["accent"].lower())

    logo = data_uri(theme["logo"])
    text, logo_count = re.subn(
        r'const BILIDING_LOGO\s*=\s*"data:image/[^"]+";',
        f'const BILIDING_LOGO="{logo}";',
        text,
        count=1,
    )
    if logo_count != 1:
        raise RuntimeError(f"{script_name}: logo replacement count was {logo_count}")

    # Social favicon code must accept the SVG data URI.
    text = text.replace(
        "const type=currentSkinId()==='feishu'?'image/svg+xml':'image/webp';",
        "const type='image/svg+xml';",
    )

    css = theme["css"].read_text().strip()
    if "`" in css or "${" in css:
        raise RuntimeError(f"{theme['css'].name} contains a template-literal terminator")
    injected = (
        f"/* {script_name} {VERSION}: appearance layer for the maintained desktop shell. */\n"
        f"const CUSTOM_SKIN_CSS=String.raw`\n{css}\n`;\n"
    )
    install_marker = "function installDingTalkDesktop() {"
    text = replace_once(text, install_marker, injected + install_marker, f"{script_name} CSS insertion")
    text = replace_once(
        text,
        FINAL_SKIN_CSS_WRAPPER,
        "skinCss=function(){return original.skinCss()+(usesSharedDesktop()?'\\n'+DING_STUDIO_CSS+'\\n'+DING_STUDIO_AVATAR_CSS+'\\n'+FEISHU_CSS:'')+'\\n'+CUSTOM_SKIN_CSS;};",
        f"{script_name} CSS wrapper",
    )

    if "4.13.9" in text[:2500]:
        raise RuntimeError(f"{script_name}: old version still present in metadata")
    return text


def build(selected: set[str], out_dir: Path, upstream: Path | None = None) -> list[Path]:
    upstream = upstream or ROOT / "BiliShu"
    out_dir.mkdir(parents=True, exist_ok=True)
    outputs: list[Path] = []
    for base_id, base in BASES.items():
        source = (upstream / base["source"]).read_text()
        for theme_id, theme in THEMES.items():
            name = f"{base['namespace']}{theme['suffix']}"
            if selected and name not in selected:
                continue
            result = apply_large_rewrites(source, base, theme, theme_id)
            target = out_dir / f"{name}.user.js"
            target.write_text(result)
            outputs.append(target)
    return outputs


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default=str(ROOT / "variant-scripts"))
    parser.add_argument("--upstream", default=str(ROOT / "BiliShu"))
    parser.add_argument("--only", nargs="*", default=[])
    args = parser.parse_args()
    outputs = build(set(args.only), Path(args.out), Path(args.upstream))
    for output in outputs:
        print(output)


if __name__ == "__main__":
    main()
