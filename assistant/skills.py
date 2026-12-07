"""PC skills: things Jarvis does on this computer without asking the AI.

Open apps, folders and websites from fixed lists, search Google or YouTube, play
music, change the volume, lock the PC, save a screenshot, tell the time and
date, report battery/CPU/RAM, and set timers.

Only the actions written here can ever happen. Anything else falls through to
the AI as a normal question, so no text from a chat can run arbitrary commands.
"""

from __future__ import annotations

import os
import re
import sys
import webbrowser
from datetime import datetime
from pathlib import Path
from typing import Any, Callable
from urllib.parse import quote_plus

# name -> (label, program). Programs are started through the Windows shell,
# which finds installed apps (winword, chrome…) and shows a UAC prompt when an
# app needs one (Task Manager).
APPS: dict[str, tuple[str, str]] = {
    "notepad": ("Notepad", "notepad.exe"),
    "calculator": ("Calculator", "calc.exe"),
    "calc": ("Calculator", "calc.exe"),
    "paint": ("Paint", "mspaint.exe"),
    "file explorer": ("File Explorer", "explorer.exe"),
    "explorer": ("File Explorer", "explorer.exe"),
    "files": ("File Explorer", "explorer.exe"),
    "my files": ("File Explorer", "explorer.exe"),
    "this pc": ("File Explorer", "explorer.exe"),
    "task manager": ("Task Manager", "taskmgr.exe"),
    "wordpad": ("WordPad", "write.exe"),
    "command prompt": ("Command Prompt", "cmd.exe"),
    "cmd": ("Command Prompt", "cmd.exe"),
    "powershell": ("PowerShell", "powershell.exe"),
    "terminal": ("PowerShell", "powershell.exe"),
    "control panel": ("Control Panel", "control.exe"),
    "snipping tool": ("Snipping Tool", "SnippingTool.exe"),
    "word": ("Microsoft Word", "winword"),
    "ms word": ("Microsoft Word", "winword"),
    "microsoft word": ("Microsoft Word", "winword"),
    "excel": ("Microsoft Excel", "excel"),
    "ms excel": ("Microsoft Excel", "excel"),
    "microsoft excel": ("Microsoft Excel", "excel"),
    "powerpoint": ("Microsoft PowerPoint", "powerpnt"),
    "ms powerpoint": ("Microsoft PowerPoint", "powerpnt"),
    "chrome": ("Google Chrome", "chrome"),
    "google chrome": ("Google Chrome", "chrome"),
    "edge": ("Microsoft Edge", "msedge"),
    "microsoft edge": ("Microsoft Edge", "msedge"),
    "firefox": ("Firefox", "firefox"),
}
LINKS: dict[str, tuple[str, str]] = {
    "settings": ("Windows Settings", "ms-settings:"),
    "windows settings": ("Windows Settings", "ms-settings:"),
    "wifi settings": ("Wi-Fi settings", "ms-settings:network-wifi"),
    "bluetooth": ("Bluetooth settings", "ms-settings:bluetooth"),
    "camera": ("Camera", "microsoft.windows.camera:"),
    "youtube": ("YouTube", "https://www.youtube.com"),
    "google": ("Google", "https://www.google.com"),
    "gmail": ("Gmail", "https://mail.google.com"),
    "whatsapp": ("WhatsApp Web", "https://web.whatsapp.com"),
    "facebook": ("Facebook", "https://www.facebook.com"),
    "instagram": ("Instagram", "https://www.instagram.com"),
    "twitter": ("X", "https://x.com"),
    "x": ("X", "https://x.com"),
    "github": ("GitHub", "https://github.com"),
    "maps": ("Google Maps", "https://maps.google.com"),
    "google maps": ("Google Maps", "https://maps.google.com"),
    "wikipedia": ("Wikipedia", "https://www.wikipedia.org"),
    "linkedin": ("LinkedIn", "https://www.linkedin.com"),
    "spotify": ("Spotify", "https://open.spotify.com"),
    "netflix": ("Netflix", "https://www.netflix.com"),
    "amazon": ("Amazon", "https://www.amazon.com"),
    "daraz": ("Daraz", "https://www.daraz.pk"),
    "reddit": ("Reddit", "https://www.reddit.com"),
    "stackoverflow": ("Stack Overflow", "https://stackoverflow.com"),
    "stack overflow": ("Stack Overflow", "https://stackoverflow.com"),
    "tiktok": ("TikTok", "https://www.tiktok.com"),
    "telegram": ("Telegram Web", "https://web.telegram.org"),
    "outlook": ("Outlook", "https://outlook.live.com"),
    "drive": ("Google Drive", "https://drive.google.com"),
    "google drive": ("Google Drive", "https://drive.google.com"),
    "calendar": ("Google Calendar", "https://calendar.google.com"),
    "google calendar": ("Google Calendar", "https://calendar.google.com"),
    "translate": ("Google Translate", "https://translate.google.com"),
    "google translate": ("Google Translate", "https://translate.google.com"),
    "news": ("Google News", "https://news.google.com"),
    "google news": ("Google News", "https://news.google.com"),
    "chatgpt": ("ChatGPT", "https://chatgpt.com"),
    "claude": ("Claude", "https://claude.ai"),
    "gemini": ("Gemini", "https://gemini.google.com"),
    "grok": ("Grok", "https://grok.com"),
}
FOLDERS: dict[str, str] = {
    "downloads": "Downloads",
    "download": "Downloads",
    "documents": "Documents",
    "my documents": "Documents",
    "desktop": "Desktop",
    "pictures": "Pictures",
    "photos": "Pictures",
    "music": "Music",
    "videos": "Videos",
}

OPEN_RE = re.compile(
    r"^\s*(?:please\s+|jarvis[,\s]+)?(?:open|launch|start)\s+(?:the\s+|my\s+)?"
    r"(?P<name>[\w .'-]+?)(?:\s+(?:app|folder|website|site))?\s*[.!]?\s*$",
    re.IGNORECASE,
)
OPEN_UR_RE = re.compile(
    r"^\s*(?:jarvis[,\s]+)?(?P<name>[\w .'-]+?)(?:\s+(?:app|folder|website|site))?\s+"
    r"(?:kholo|khol\s*do|kholein|kholen|open\s*karo|open\s*kar\s*do|chalao|chala\s*do|start\s*karo)"
    r"\s*[.!]?\s*$",
    re.IGNORECASE,
)
DOMAIN_RE = re.compile(r"^(?:www\.)?[a-z0-9-]+(?:\.[a-z0-9-]+)*\.[a-z]{2,24}$", re.IGNORECASE)
PLAY_RE = re.compile(
    r"^\s*(?:please\s+|jarvis[,\s]+)?play\s+"
    r"(?!.*\b(?:game|games|with\s+me|quiz|chess|ludo|tic\s*tac\s*toe|rpg|role)\b)"
    r"(?P<query>.+?)\s*[.!]?\s*$",
    re.IGNORECASE,
)
# Roman Urdu needs a music word, so "yeh code chalao" is never taken as a song.
PLAY_UR_RE = re.compile(
    r"^\s*(?:jarvis[,\s]+)?(?P<query>.*\b(?:song|songs|gana|gaana|gaane|music|naat|qawwali)\b.*?)\s+"
    r"(?:play\s*karo|play\s*kar\s*do|chalao|chala\s*do|bajao|laga\s*do|lagao|sunao)\s*[.!]?\s*$",
    re.IGNORECASE,
)
SEARCH_RE = re.compile(
    r"^\s*(?:please\s+|jarvis[,\s]+)?(?:google\s+search\s+(?:for\s+)?|google\s+for\s+|"
    r"search\s+(?:on\s+|in\s+)?google\s+(?:for\s+)?)(?P<query>.+?)\s*[.!]?\s*$",
    re.IGNORECASE,
)
SEARCH_UR_RE = re.compile(
    r"^\s*(?:jarvis[,\s]+)?(?:google\s+(?:pe|par|per)\s+(?P<q1>.+?)\s+(?:search|talash|dhoondo|dhundo)"
    r"(?:\s*karo|\s*kar\s*do|\s*kardo)?|(?P<q2>.+?)\s+google\s+(?:karo|kar\s*do|kardo|search\s*karo|"
    r"(?:pe|par|per)\s+search\s*karo))\s*[.!]?\s*$",
    re.IGNORECASE,
)
YOUTUBE_SEARCH_RE = re.compile(
    r"^\s*(?:please\s+|jarvis[,\s]+)?(?:search\s+(?:on\s+|in\s+)?youtube\s+(?:for\s+)?|"
    r"youtube\s+search\s+(?:for\s+)?)(?P<query>.+?)\s*[.!]?\s*$"
    r"|^\s*(?:jarvis[,\s]+)?youtube\s+(?:pe|par|per)\s+(?P<query_ur>.+?)\s+"
    r"(?:search|dhoondo|dhundo)(?:\s*karo|\s*kar\s*do)?\s*[.!]?\s*$",
    re.IGNORECASE,
)
_UNIT = (
    r"(?P<unit>seconds?|secs?|s|minutes?|mins?|mints?|minat|m|hours?|hrs?|h|"
    r"ghant[ae]|ghanton)"
)
TIMER_RE = re.compile(
    r"^\s*(?:please\s+|jarvis[,\s]+)?(?:set\s+(?:a\s+|an\s+)?)?(?:timer|alarm|reminder)\s+"
    r"(?:for\s+)?(?P<n>\d{1,4})\s*" + _UNIT +
    r"(?:\s+(?:to|for|called|named|about)\s+(?P<label>.+?))?\s*[.!]?\s*$",
    re.IGNORECASE,
)
REMIND_RE = re.compile(
    r"^\s*(?:please\s+|jarvis[,\s]+)?remind\s+me\s+in\s+(?P<n>\d{1,4})\s*" + _UNIT +
    r"(?:\s+(?:to|about|that)\s+(?P<label>.+?))?\s*[.!]?\s*$",
    re.IGNORECASE,
)
TIMER_UR_RE = re.compile(
    r"^\s*(?:jarvis[,\s]+)?(?P<n>\d{1,4})\s*" + _UNIT +
    r"\s+(?:ka|ki|ke)\s+(?:timer|alarm|reminder)\s+"
    r"(?:lagao|laga\s*do|set\s*karo|set\s*kar\s*do|lagaen|lagayein)\s*[.!]?\s*$",
    re.IGNORECASE,
)
TIME_RE = re.compile(
    r"^\s*(?:jarvis[,\s]+)?(?:what(?:'s|\s+is)\s+the\s+time(?:\s+now)?|what\s+time\s+is\s+it(?:\s+now)?"
    r"|(?:abhi\s+)?(?:time|waqt|samay)\s+kya\s+(?:hai|hua\s+hai|ho\s+raha\s+hai)"
    r"|kitne\s+baj(?:e|\s+gaye)(?:\s+(?:hain|hai|hen))?)\s*\??\s*$",
    re.IGNORECASE,
)
DATE_RE = re.compile(
    r"^\s*(?:jarvis[,\s]+)?(?:what(?:'s|\s+is)\s+(?:the\s+)?(?:date|day)(?:\s+today)?"
    r"|what\s+day\s+is\s+(?:it|today)|today'?s\s+date"
    r"|aaj\s+(?:ki\s+)?(?:date|tareekh|tarikh)\s+kya\s+hai"
    r"|aaj\s+(?:kya|kaun\s+sa|kon\s+sa)\s+din\s+hai)\s*\??\s*$",
    re.IGNORECASE,
)
VOLUME_RE = re.compile(
    r"^\s*(?:please\s+|jarvis[,\s]+)?(?:"
    r"(?P<up>volume\s+up|turn\s+(?:the\s+)?volume\s+up|turn\s+up\s+the\s+volume|"
    r"increase\s+(?:the\s+)?volume|raise\s+(?:the\s+)?volume|louder)|"
    r"(?P<down>volume\s+down|turn\s+(?:the\s+)?volume\s+down|turn\s+down\s+the\s+volume|"
    r"decrease\s+(?:the\s+)?volume|lower\s+(?:the\s+)?volume|quieter)|"
    r"(?P<mute>(?:un)?mute(?:\s+(?:the\s+)?(?:volume|sound|audio|pc|computer))?))"
    r"\s*[.!]?\s*$",
    re.IGNORECASE,
)
VOLUME_UR_RE = re.compile(
    r"^\s*(?:jarvis[,\s]+)?(?:awaz|awaaz|aawaz|volume|sound)\s+(?:"
    r"(?P<up>barhao|barha\s*do|badhao|badha\s*do|tez\s*karo|tez\s*kar\s*do|zyada\s*karo|"
    r"ziada\s*karo|upar\s*karo)|"
    r"(?P<down>kam\s*karo|kam\s*kar\s*do|ahista\s*karo|neeche\s*karo|halki\s*karo)|"
    r"(?P<mute>band\s*karo|band\s*kar\s*do|mute\s*karo|mute\s*kar\s*do|khol\s*do|on\s*karo))"
    r"\s*[.!]?\s*$",
    re.IGNORECASE,
)
LOCK_RE = re.compile(
    r"^\s*(?:please\s+|jarvis[,\s]+)?(?:lock\s+(?:my\s+|the\s+|this\s+)?"
    r"(?:pc|computer|laptop|screen|system|windows)|"
    r"(?:pc|computer|laptop|screen|system)\s+lock\s+(?:karo|kar\s*do|kardo))\s*[.!]?\s*$",
    re.IGNORECASE,
)
SCREENSHOT_RE = re.compile(
    r"^\s*(?:please\s+|jarvis[,\s]+)?(?:(?:take|save|capture)\s+(?:a\s+)?screen\s*shot"
    r"(?:\s+of\s+(?:my|the)\s+screen)?|screen\s*shot\s+(?:lo|le\s*lo|lelo|karo|kar\s*lo|kar\s*do))"
    r"\s*[.!]?\s*$",
    re.IGNORECASE,
)
SYSTEM_RE = re.compile(
    r"^\s*(?:jarvis[,\s]+)?(?:"
    r"(?:show\s+|check\s+)?(?:my\s+)?(?:system|pc|computer|laptop)\s+"
    r"(?:status|info|information|health|report)"
    r"|(?:how\s+much\s+)?battery(?:\s+(?:status|level|left|percentage))?"
    r"|(?:what(?:'s|\s+is)\s+(?:my|the)\s+)?(?:battery|cpu|ram|memory)\s+(?:usage|level|status)"
    r"|battery\s+(?:kitni|kitna|kya)\s+(?:hai|he|reh\s+gayi\s+hai)"
    r"|(?:system|pc|computer|laptop)\s+(?:ka|ki)\s+(?:status|haal|halat)(?:\s+(?:batao|kya\s+hai))?"
    r")\s*\??\s*$",
    re.IGNORECASE,
)

VK_VOLUME_MUTE, VK_VOLUME_DOWN, VK_VOLUME_UP = 0xAD, 0xAE, 0xAF
VOLUME_STEPS = 5  # Each key press moves Windows volume by 2%.
MAX_TIMER_SECONDS = 24 * 3600


def _seconds(amount: str, unit: str) -> int:
    unit = unit.lower()
    scale = 3600 if unit[0] in "hg" else 60 if unit[0] == "m" else 1
    return int(amount) * scale


def _duration(seconds: int) -> str:
    hours, rest = divmod(seconds, 3600)
    minutes, secs = divmod(rest, 60)
    parts = [
        f"{value} {name}{'' if value == 1 else 's'}"
        for value, name in ((hours, "hour"), (minutes, "minute"), (secs, "second"))
        if value
    ]
    return " ".join(parts) or "0 seconds"


def _timer(match: re.Match[str]) -> dict[str, Any] | None:
    seconds = _seconds(match.group("n"), match.group("unit"))
    if not 0 < seconds <= MAX_TIMER_SECONDS:
        return None
    label = (match.groupdict().get("label") or "").strip()
    return {"kind": "timer", "seconds": seconds, "note": label, "label": f"timer for {_duration(seconds)}"}


def _open_name(name: str) -> dict[str, Any] | None:
    name = name.strip().lower()
    if name in APPS:
        return {"kind": "app", "name": name, "label": APPS[name][0]}
    if name in LINKS:
        return {"kind": "link", "name": name, "label": LINKS[name][0]}
    if name in FOLDERS:
        return {"kind": "folder", "name": name, "label": FOLDERS[name]}
    if DOMAIN_RE.match(name):
        return {"kind": "site", "url": f"https://{name}", "label": name}
    return None


def detect(text: str) -> dict[str, Any] | None:
    """Return the skill a message asks for, or None if it is a normal question."""
    if len(text) > 160 or "\n" in text.strip():
        return None
    for pattern in (TIMER_RE, REMIND_RE, TIMER_UR_RE):
        match = pattern.match(text)
        if match:
            return _timer(match)
    if TIME_RE.match(text):
        return {"kind": "time", "label": "the time"}
    if DATE_RE.match(text):
        return {"kind": "date", "label": "the date"}
    for pattern in (VOLUME_RE, VOLUME_UR_RE):
        match = pattern.match(text)
        if match:
            action = next(k for k in ("up", "down", "mute") if match.group(k))
            return {"kind": "volume", "action": action, "label": f"volume {action}"}
    if LOCK_RE.match(text):
        return {"kind": "lock", "label": "lock the PC"}
    if SCREENSHOT_RE.match(text):
        return {"kind": "screenshot", "label": "screenshot"}
    if SYSTEM_RE.match(text):
        return {"kind": "system", "label": "system status"}
    match = SEARCH_RE.match(text) or SEARCH_UR_RE.match(text)
    if match:
        query = next(v for k, v in match.groupdict().items() if v and k in ("query", "q1", "q2"))
        return {"kind": "search", "query": query.strip(), "label": f"Google: {query.strip()}"}
    match = YOUTUBE_SEARCH_RE.match(text)
    if match:
        query = (match.group("query") or match.group("query_ur") or "").strip()
        return {"kind": "ytsearch", "query": query, "label": f"YouTube: {query}"}
    for pattern in (OPEN_RE, OPEN_UR_RE):
        match = pattern.match(text)
        if match:
            skill = _open_name(match.group("name"))
            if skill:
                return skill
    for pattern in (PLAY_RE, PLAY_UR_RE):
        match = pattern.match(text)
        if match:
            query = match.group("query").strip()
            return {"kind": "play", "query": query, "label": query}
    return None


def _open_target(target: str) -> None:
    if sys.platform == "win32":
        os.startfile(target)  # noqa: S606 - targets come only from the fixed lists above
    else:
        webbrowser.open(target)


def _press_key(vk: int, times: int = 1) -> None:
    import ctypes

    user32 = ctypes.windll.user32  # type: ignore[attr-defined]
    for _ in range(times):
        user32.keybd_event(vk, 0, 0, 0)
        user32.keybd_event(vk, 0, 2, 0)  # KEYEVENTF_KEYUP


def known_folder(name: str) -> Path:
    """A user folder, following OneDrive's redirect of Desktop, Documents and Pictures."""
    home = Path.home()
    for base in (home / "OneDrive", home):
        path = base / name
        if path.is_dir():
            return path
    return home


def _system_status() -> str:
    import psutil

    lines = ["**System status**", ""]
    battery = psutil.sensors_battery()
    if battery is not None:
        plug = "charging" if battery.power_plugged else "on battery"
        left = ""
        if not battery.power_plugged and battery.secsleft not in (
            psutil.POWER_TIME_UNLIMITED,
            psutil.POWER_TIME_UNKNOWN,
        ):
            left = f", about {_duration(int(battery.secsleft) // 60 * 60)} left"
        lines.append(f"- Battery: **{battery.percent:.0f}%** ({plug}{left})")
    lines.append(f"- CPU: **{psutil.cpu_percent(interval=0.5):.0f}%** in use")
    memory = psutil.virtual_memory()
    lines.append(
        f"- RAM: **{memory.percent:.0f}%** in use "
        f"({memory.used / 2**30:.1f} of {memory.total / 2**30:.1f} GB)"
    )
    disk = psutil.disk_usage(Path.home().anchor)
    lines.append(
        f"- Disk {Path.home().anchor.rstrip(os.sep) or '/'}: "
        f"**{disk.free / 2**30:.0f} GB free** of {disk.total / 2**30:.0f} GB"
    )
    return "\n".join(lines)


def _save_screenshot() -> str:
    from PIL import ImageGrab

    folder = known_folder("Pictures") / "Jarvis Screenshots"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"screenshot-{datetime.now():%Y%m%d-%H%M%S}.png"
    ImageGrab.grab().save(path)
    return f"Screenshot saved: `{path}`"


def perform(
    skill: dict[str, Any],
    find_videos: Callable[[str], list[dict[str, str]]],
    open_target: Callable[[str], None] = _open_target,
) -> str:
    """Carry out a detected skill and return a short reply for the chat."""
    kind = skill["kind"]
    if kind == "app":
        label, program = APPS[skill["name"]]
        try:
            open_target(program)
        except OSError:
            return f"I could not open **{label}**. It may not be installed on this PC."
        return f"Opened **{label}**."
    if kind == "link":
        open_target(LINKS[skill["name"]][1])
        return f"Opened **{skill['label']}**."
    if kind == "folder":
        folder = known_folder(FOLDERS[skill["name"]])
        open_target(str(folder))
        return f"Opened your **{skill['label']}** folder."
    if kind == "site":
        open_target(skill["url"])
        return f"Opened **{skill['label']}**."
    if kind == "search":
        open_target(f"https://www.google.com/search?q={quote_plus(skill['query'])}")
        return f"Searched Google for **{skill['query']}**."
    if kind == "ytsearch":
        open_target(f"https://www.youtube.com/results?search_query={quote_plus(skill['query'])}")
        return f"Searched YouTube for **{skill['query']}**."
    if kind == "time":
        return f"It is **{datetime.now():%I:%M %p}** now."
    if kind == "date":
        return f"Today is **{datetime.now():%A, %d %B %Y}**."
    if kind == "volume":
        if sys.platform != "win32":
            return "Volume control works on Windows only."
        if skill["action"] == "mute":
            _press_key(VK_VOLUME_MUTE)
            return "Toggled **mute**."
        up = skill["action"] == "up"
        _press_key(VK_VOLUME_UP if up else VK_VOLUME_DOWN, VOLUME_STEPS)
        return f"Volume **{'up' if up else 'down'}** by 10%."
    if kind == "lock":
        if sys.platform != "win32":
            return "Locking works on Windows only."
        import ctypes

        ctypes.windll.user32.LockWorkStation()  # type: ignore[attr-defined]
        return "Locked the PC."
    if kind == "screenshot":
        return _save_screenshot()
    if kind == "system":
        return _system_status()
    if kind == "timer":
        note = f" for **{skill['note']}**" if skill.get("note") else ""
        return (
            f"Timer set{note}: **{_duration(skill['seconds'])}**. I'll ring when it's "
            "done — keep this Jarvis page open."
        )
    query = skill["query"]
    try:
        videos = find_videos(query)
    except Exception:
        videos = []
    if videos:
        open_target(videos[0]["url"])
        return f"Playing **{videos[0]['title']}** on YouTube."
    open_target(f"https://www.youtube.com/results?search_query={quote_plus(query)}")
    return f"Opened YouTube results for **{query}**."
