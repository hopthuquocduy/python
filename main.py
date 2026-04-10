import os, re, json, requests, sys
from PIL import Image

HEADERS = {
    "User-Agent": "Mozilla/5.0",
    "Accept-Language": "vi-VN,vi;q=0.9"
}

session = requests.Session()

# ================= PATH =================
def base_path():
    return os.path.dirname(__file__)

# ================= COOKIE =================
def load_cookies(site):
    file = "dienmayxanh.json" if site == "dmx" else "thegioididong.json"
    path = os.path.join(base_path(), file)

    if not os.path.exists(path):
        return False, f"❌ Không thấy file: {file}"

    try:
        with open(path, "r", encoding="utf-8") as f:
            cookies = json.load(f)

        session.cookies.clear()
        session.cookies.update({c["name"]: c["value"] for c in cookies if "name" in c})

        return True, f"✅ Đã load cookie: {file}"
    except Exception as e:
        return False, f"❌ Lỗi cookie: {e}"


# ================= COMMON =================
def clean_image_url(url):
    if not url: return None
    return re.sub(r'-\d+x\d+(?=\.(jpg|jpeg|png))', '', url)


# ================= LOGIC =================
def download_links(text, folder):
    links = [l.strip() for l in text.splitlines() if l.strip()]
    if not links: return "❌ Không có link"

    os.makedirs(folder, exist_ok=True)

    for i, url in enumerate(links, 1):
        try:
            r = session.get(url, timeout=10)
            if r.status_code == 200:
                name = re.search(r"/(\d{6})/", url)
                name = name.group(1) if name else str(i)
                with open(os.path.join(folder, f"{name}.jpg"), "wb") as f:
                    f.write(r.content)
        except:
            pass

    return "✅ Tải xong ảnh"


def run_watermark(wtm, inp, out):
    if not wtm:
        return "❌ Chưa chọn watermark"

    wm = Image.open(wtm).convert("RGBA")
    files = os.listdir(inp)
    os.makedirs(out, exist_ok=True)

    for f in files:
        try:
            if f.lower().endswith(("jpg","jpeg","png")):
                base = Image.open(os.path.join(inp,f)).convert("RGBA")
                wm2 = wm.resize(base.size)
                img = Image.alpha_composite(base, wm2).convert("RGB")
                img.save(os.path.join(out,f), quality=95)
        except:
            pass

    return "✅ Gắn watermark xong"


def fetch_api(pid, site):
    url = f"https://www.dienmayxanh.com/apiweb/productdetails?productId={pid}" if site=="dmx" else f"https://www.thegioididong.com/apiweb/productdetails?productId={pid}"
    try:
        r = session.get(url, headers=HEADERS, timeout=10)
        data = r.json()
        simage = data.get("SIMAGE") or data.get("simage")

        if isinstance(data, dict):
            for k in ["data","product","Product"]:
                if k in data:
                    simage = simage or data[k].get("SIMAGE")

        if simage:
            imgs = json.loads(simage)
            return next((i.get("PictureUrl") for i in imgs if i.get("IsThumb")), imgs[0].get("PictureUrl"))
    except:
        return None


def fetch_page(pid, site):
    url = f"https://www.dienmayxanh.com/sp-{pid}" if site=="dmx" else f"https://www.thegioididong.com/sp-{pid}"
    try:
        r = session.get(url, headers=HEADERS, timeout=10)
        m = re.search(r'og:image.*content="([^"]+)"', r.text)
        return m.group(1) if m else None
    except:
        return None


def download_thumb(ids_text, site, folder):
    ids = [i.strip() for i in ids_text.splitlines() if i.strip()]
    if not ids:
        return "❌ Không có ID"

    ok, msg = load_cookies(site)
    log = [msg]

    os.makedirs(folder, exist_ok=True)

    for pid in ids:
        try:
            thumb = fetch_api(pid, site) or fetch_page(pid, site)
            thumb = clean_image_url(thumb)

            if not thumb:
                log.append(f"{pid} ❌ không có ảnh")
                continue

            r = session.get(thumb, timeout=15)
            if r.status_code == 200:
                with open(os.path.join(folder, f"{pid}.jpg"), "wb") as f:
                    f.write(r.content)
                log.append(f"{pid} ✅")
        except Exception as e:
            log.append(f"{pid} ❌ {e}")

    log.append("🎉 Hoàn tất")
    return "\n".join(log)