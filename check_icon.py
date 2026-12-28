import re
from pathlib import Path

M3U_FILE = Path("IPTV_Merged.m3u")
ICON_DIR = Path("tv_icons")

# 1. 读取现有图标文件名（同时支持 .png 和 .PNG）
existing_icons = {
    p.stem for p in ICON_DIR.iterdir()
    if p.is_file() and p.suffix.lower() == ".png"
}

# 2. 常见别名映射（m3u 去掉画质后缀后的频道名 -> 现有图标文件名）
ALIAS_MAP = {
    "新闻综合": "上海新闻综合",
    "都市频道": "上海都市频道",
    "第一财经": "上海第一财经",
    "CETV-1": "中国教育-1",
    "CETV-2": "中国教育-2",
    "CETV-3": "中国教育-3",
    "CETV-4": "中国教育-4",
    "澳门莲花": "莲花卫视",
}

def normalize_candidates(name: str):
    n = name.strip()
    # 先去掉画质后缀，方便后续命中 ALIAS_MAP
    stripped = re.sub(
        r"\s*(HD|4K|8K|超高清|超清|高码|高清|-HD)$",
        "",
        n,
        flags=re.IGNORECASE,
    )
    candidates = [n, stripped]

    for key in (n, stripped):
        if key in ALIAS_MAP:
            candidates.append(ALIAS_MAP[key])

    # 兼容 CCTV-1 综合、CCTV-4K 超高清、CCTV13（无横杠）
    m = re.match(r"^CCTV-?(\d+\+?|4K|8K)\b", n, flags=re.IGNORECASE)
    if m:
        candidates.append(f"CCTV-{m.group(1).upper()}")

    # 兼容 "CCTV 怀旧剧场" -> "怀旧剧场"
    if n.startswith("CCTV "):
        candidates.append(n.replace("CCTV ", "", 1).strip())

    return candidates

missing = []
seen = set()

for line in M3U_FILE.read_text(encoding="utf-8", errors="ignore").splitlines():
    if line.startswith("#EXTINF"):
        ch_name = line.split(",")[-1].strip()
        if ch_name in seen:
            continue
        seen.add(ch_name)

        if not any(c in existing_icons for c in normalize_candidates(ch_name)):
            missing.append(ch_name)

print(f"现有图标总数: {len(existing_icons)}")
print(f"真正缺失图标频道数: {len(missing)}\n")
for name in missing:
    print(f"- {name}")