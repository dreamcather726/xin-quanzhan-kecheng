from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from pathlib import Path
from urllib.parse import unquote, urljoin, urlparse
import json
import re
import sys

from bs4 import BeautifulSoup
from PIL import Image
import requests


ROOT = Path(__file__).resolve().parent.parent
DEST = ROOT / "work" / "public_course_media"
DEST.mkdir(exist_ok=True)
COMMONS = "https://commons.wikimedia.org/wiki/File:"
TAO_TB = "https://tao.hooos.com/goods_9z2jYaVuBtOa75omdVU22bUQt6-p3j775cR6Q2gOXkIn.html"
TAO_DRV = "https://www.taouq.com/id-awB3PkKtotMJ2rXXK6uQQ5hjty-DokRR8Ipe5MNdXZsq/"
TAO_MULTI = "https://tao.k7dj.com/goods-Kj93yd5S3toBDGA9zycmmVuJtW-vz2ooBs8Dj98yGYto.html"
SOURCES = [
    ("robot_arm", COMMONS + "Mecanum_Wheel_Robot_with_an_Arm.jpg", "commons"),
    ("differential", COMMONS + "Differential_Drive_Kinematics_of_a_Wheeled_Mobile_Robot.svg", "commons"),
    ("ackermann", COMMONS + "Ackermann_steering_linkage.png", "commons"),
    ("omni", COMMONS + "Robot_omnidirectional_drive.PNG", "commons"),
    ("spot", COMMONS + "Spot_by_Boston_Dynamics.jpg", "commons"),
    ("dc_motor_animation", COMMONS + "Animation_einer_Gleichstrommaschine.gif", "commons"),
    ("gear_animation", COMMONS + "Planetary_Gear_Animation.gif", "commons"),
    ("multimeter", COMMONS + "Multimetr.jpg", "commons"),
    ("battery", COMMONS + "Lithium_polymer_battery_(11.1_volts).jpg", "commons"),
    ("mecanum", "https://www.gobilda.com/96mm-mecanum-wheel-set-70a-durometer-bearing-supported-rollers/", "og"),
    ("tracked", "https://www.pololu.com/product/1418/pictures", "product"),
    ("motor", "https://www.pololu.com/product/2821", "product"),
    ("gear_motor", "https://www.pololu.com/product/4752/pictures", "product"),
    ("encoder", "https://www.pololu.com/picture/view/0J6851", "product"),
    ("drv_reference", "https://www.pololu.com/picture/view/0J3866", "product"),
    ("tb_reference", "https://www.pololu.com/picture/view/0J927", "product"),
    ("stm32", "https://www.st.com/en/evaluation-tools/nucleo-f401re.html", "stm"),
    ("esp32", "https://docs.espressif.com/projects/esp-dev-kits/zh_CN/latest/esp32s3/esp32-s3-devkitc-1/user_guide_v1.1.html", "esp"),
    ("ldo", "https://www.electrodragon.com/product/lm1117-regulator-output-module-shield/", "og"),
    ("buck", "https://www.pololu.com/picture/view/0J5850", "product"),
    ("tao_tb", TAO_TB, "tao"),
    ("tao_drv", TAO_DRV, "tao"),
    ("tao_multi", TAO_MULTI, "tao"),
    ("tao_drv_hoo", "https://tao.hooos.com/goods_846AwBKCnt9NaN2rPnugg9hbt8-DokRR8Ipe5MNdXZsq.html", "tao"),
    ("tao_l298", "https://tao.hooos.com/goods_7O947mNf4t5YJJNA2junZeHMtV-ejZ00KFGRMwoMdUzo.html", "tao"),
    ("tao_l298_alt", "https://tao.hooos.com/goods_561981506955.html", "tao"),
    ("spot_direct", "https://upload.wikimedia.org/wikipedia/commons/0/00/Spot_by_Boston_Dynamics.jpg", "direct"),
    ("meter_direct", "https://upload.wikimedia.org/wikipedia/commons/7/70/Multimetr.jpg", "direct"),
    ("battery_direct", "https://upload.wikimedia.org/wikipedia/commons/0/07/Lithium_polymer_battery_%2811.1_volts%29.jpg", "direct"),
    ("stm32_direct", "https://www.st.com/bin/ecommerce/api/image.PF260000.en.feature-description-include-personalized-no-cpn-large.jpg", "direct"),
    ("stm32_vendor", "https://vishaworld.com/cdn/shop/files/STM32F401RE_NUCLEO_Development_Board_1_1024x.jpg?v=1768631809", "direct"),
    ("spot_alt", "https://i.blogs.es/d540f2/spotmini1/1366_2000.jpg", "direct"),
    ("meter_alt", "https://cdn.sparkfun.com/assets/learn_tutorials/1/01_Multimeter_Tutorial-01.jpg", "direct"),
    ("battery_alt", "https://www.spektrumrc.com/dw/image/v2/BFBR_PRD/on/demandware.static/-/Sites-horizon-master/default/dw6486e5ed/Images/SPM/SPMX22003S50_A0_BFAXH4WV.jpg?sh=800&sm=fit&sw=800", "direct"),
    ("battery_vendor", "https://nankinhobby.com/cdn/shop/files/SPMX223S30_A0_BNP3TTL8.jpg?v=1741306515&width=990", "direct"),
]


def request(url, ref=None):
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36"}
    if ref:
        headers["Referer"] = ref
    r = requests.get(url, headers=headers, timeout=(8, 21))
    r.raise_for_status()
    return r


def candidates(soup, page, kind):
    candidate = []
    def add(value):
        if value:
            u = urljoin(page, value)
            if urlparse(u).scheme == "https":
                candidate.append(u)
    if kind == "commons":
        direct = soup.select_one(".fullImageLink a")
        img = soup.select_one(".fullImageLink img")
        if direct and not direct.get("href", "").lower().endswith(".svg"):
            add(direct.get("href"))
        if img:
            add(img.get("src"))
        return list(dict.fromkeys(candidate))
    if kind == "esp":
        for img in soup.select("img"):
            if "esp32-s3-devkitc-1" in str(img).lower():
                add(img.get("src"))
        return list(dict.fromkeys(candidate))
    if kind == "product":
        for img in soup.select("img"):
            src = img.get("src", "")
            if "/picture/" in src and "/view/" not in src:
                add(src)
    if kind in {"og", "stm", "product"}:
        for image in soup.select("meta[property='og:image'], meta[name='og:image']"):
            add(image.get("content"))
    if kind == "stm":
        for item in soup.select("img"):
            for value in (item.get("src"), item.get("data-src")):
                if value and re.search(r"(mb1136|nucleo|f401re)", value, re.I):
                    add(value)
    if kind == "og":
        for item in soup.select("img"):
            for value in (item.get("data-src"), item.get("src")):
                if value and re.search(r"(mecanum|ams1117|regulator)", value, re.I):
                    add(value)
    if kind == "tao":
        for item in soup.select("img"):
            for value in (item.get("data-src"), item.get("src"), item.get("data-original")):
                if value and "alicdn.com" in value:
                    add(value)
        for raw in re.findall(r'(?:https:)?//(?:img|gw|g)\.alicdn\.com/[^"\'\s<>,]+', str(soup)):
            add(raw)
        normalized = []
        for u in candidate:
            if not re.search(r"\.(jpg|jpeg|png|webp)", u, re.I):
                continue
            normalized.append(re.sub(r"(\.(?:jpg|jpeg|png|webp))[_\.].*$", r"\1", u, flags=re.I))
        candidate = normalized
    return list(dict.fromkeys(candidate))


def save_images(source):
    name, uri, kind = source
    try:
        page = request(uri)
        if kind == "direct":
            urls = [uri]
        else:
            soup = BeautifulSoup(page.content, "html.parser")
            urls = candidates(soup, page.url, kind)
        desired = 6 if kind == "tao" else (2 if kind == "esp" or name in {"stm32", "mecanum", "tracked", "gear_motor"} else 1)
        rows = []
        for url in urls[:16]:
            try:
                r = page if kind == "direct" else request(url, page.url)
                im = Image.open(BytesIO(r.content))
                if min(im.size) < (140 if kind == "tao" else 115):
                    continue
                im.load()
                extension = Image.registered_extensions()
                suffix = {"GIF": ".gif", "JPEG": ".jpg", "PNG": ".png", "WEBP": ".webp"}.get(im.format)
                if suffix not in extension:
                    continue
                file = DEST / f"{name}_{len(rows)+1}{suffix}"
                file.write_bytes(r.content)
                rows.append({"file": file.name, "size": im.size, "frames": getattr(im, "n_frames", 1), "url": url})
                if len(rows) >= desired:
                    break
            except (ValueError, OSError, requests.RequestException):
                continue
        return name, {"page": page.url, "images": rows, "candidate_count": len(urls)}
    except requests.RequestException as error:
        return name, {"page": uri, "images": [], "error": type(error).__name__, "status": getattr(error.response, "status_code", None)}


todo = [s for s in SOURCES if not sys.argv[1:] or s[0] in sys.argv[1:]]
with ThreadPoolExecutor(max_workers=9) as pool:
    manifest = dict(pool.map(save_images, todo))
past_path = DEST / "manifest.json"
if past_path.exists() and sys.argv[1:]:
    previous = json.loads(past_path.read_text(encoding="utf-8"))
    previous.update(manifest)
    past_path.write_text(json.dumps(previous, ensure_ascii=False, indent=2), encoding="utf-8")
else:
    past_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
for name, result in manifest.items():
    print(name, result.get("status", ""), [(e["file"], e["size"], e["frames"]) for e in result["images"]], result.get("candidate_count"))
