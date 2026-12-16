#!/usr/bin/env python3
"""Wikimedia Commons yardimcisi (API degil, normal sayfalar; paylasimli IP'de API kisitli).
Kullanim:
  python3 tools/commons.py search "kerley b lines x-ray"        -> aday dosya adlari (JSON)
  python3 tools/commons.py cat "Category:X-rays of the chest"   -> kategorideki dosyalar ve alt kategoriler
  python3 tools/commons.py info "File:Ornek.jpg"                -> lisans, yazar, aciklama, boyut (JSON)
  python3 tools/commons.py get "File:Ornek.jpg" img/2026-12-17/K.webp [maxw]
  python3 tools/commons.py sheet out.png "File:A.jpg" "File:B.png" ...   -> numarali kucuk resim tablosu (gozle kontrol icin)
Yalnizca serbest lisanslar kabul edilir: CC0, kamu malı (PD), CC BY, CC BY-SA. NC/ND ve 'fair use' reddedilir.
"""
import sys, re, json, time, html, io, os, urllib.parse, urllib.request

UA = "Mozilla/5.0 (compatible; RadyolojiBilgiYarismasi/1.0; +https://github.com/alparslanmuhammed68/radyoloji-az)"
BASE = "https://commons.wikimedia.org"
_last = [0.0]

def fetch(url, binary=False, tries=3):
    for k in range(tries):
        wait = 3.0 - (time.time() - _last[0])
        if wait > 0: time.sleep(wait)
        _last[0] = time.time()
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=40) as r:
                data = r.read()
                return data if binary else data.decode("utf-8", "replace")
        except Exception as e:
            if k == tries - 1: raise
            time.sleep(4 * (k + 1))

def clean(s):
    s = re.sub(r"<[^>]+>", " ", s or "")
    return re.sub(r"\s+", " ", html.unescape(s)).strip()

def norm_title(t):
    t = t.strip()
    if not t.lower().startswith("file:"): t = "File:" + t
    return t

def search(q, n=15):
    url = BASE + "/w/index.php?" + urllib.parse.urlencode({"search": q, "title": "Special:Search", "ns6": 1, "fulltext": 1, "limit": n})
    for k in range(5):
        s = fetch(url)
        if "too busy" not in s: break
        time.sleep(6 + 6 * k)
    else:
        raise SystemExit("Commons aramasi su an mesgul; 'cat' komutunu ya da WebSearch (site:commons.wikimedia.org) kullan.")
    out = []
    for m in re.finditer(r'<div class="mw-search-result-heading"><a href="[^"]*" title="(File:[^"]+)"', s):
        t = html.unescape(m.group(1))
        if re.search(r"\.(jpe?g|png|gif|webp|svg|tiff?)$", t, re.I) and t not in out:
            out.append(t)
    if not out:  # yedek ayrıştırma
        for m in re.finditer(r'title="(File:[^"]+\.(?:jpe?g|png|gif|webp|svg|tiff?))"', s, re.I):
            t = html.unescape(m.group(1))
            if t not in out: out.append(t)
    return out[:n]

FREE = re.compile(r"^(cc0|public domain|pd\b|pd-|no restrictions|cc[ -]by(-sa)?[ -]?\d|cc[ -]by(-sa)?$|cc by(-sa)? \d)", re.I)

def cat(name):
    if not name.lower().startswith("category:"): name = "Category:" + name
    s = fetch(BASE + "/wiki/" + urllib.parse.quote(name.replace(" ", "_")))
    files = []
    for t in re.findall(r'href="/wiki/(File:[^"#]+)"', s):
        t = html.unescape(urllib.parse.unquote(t)).replace("_", " ")
        if t not in files and re.search(r"\.(jpe?g|png|gif|webp|svg|tiff?)$", t, re.I): files.append(t)
    subs = []
    for t in re.findall(r'href="/wiki/(Category:[^"#]+)"', s):
        t = html.unescape(urllib.parse.unquote(t)).replace("_", " ")
        if t not in subs and t != name and not re.search(r"CC-|GFDL|License|Self-published|Hidden|Media needing|Uploaded|Pages with|Files with", t): subs.append(t)
    return {"category": name, "files": files[:60], "subcategories": subs[:40]}

def info(title):
    title = norm_title(title)
    s = fetch(BASE + "/wiki/" + urllib.parse.quote(title.replace(" ", "_")))
    s2 = s.replace("&#95;", "_")
    lic = [clean(x) for x in re.findall(r'class="licensetpl_short"[^>]*>(.*?)<', s2)]
    link = [clean(x) for x in re.findall(r'class="licensetpl_link"[^>]*>(.*?)<', s2)]
    aut = re.search(r'id="fileinfotpl_aut".*?</td>\s*<td[^>]*>(.*?)</td>', s2, re.S)
    desc = {}
    for lang in ("tr", "en"):
        m = re.search(r'<div class="description mw-content-ltr %s"[^>]*>(.*?)</div>' % lang, s2, re.S)
        if m: desc[lang] = clean(re.sub(r'<span class="language[^>]*>.*?</span>', "", m.group(1)))[:400]
    if not desc:
        m = re.search(r'id="fileinfotpl_desc".*?</td>\s*<td[^>]*>(.*?)</td>', s2, re.S)
        if m: desc["?"] = clean(m.group(1))[:400]
    dims = re.search(r'(\d[\d,.]*)\s*&#215;\s*(\d[\d,.]*)\s*pixels', s) or re.search(r'(\d[\d,.]*)\s*×\s*(\d[\d,.]*)\s*pixels', s)
    nc = any(re.search(r"\bnc\b|non-?commercial|\bnd\b|no ?deriv|fair use", l, re.I) for l in lic)
    ok = bool(lic) and not nc and any(FREE.search(l) for l in lic)
    cats = [html.unescape(c) for c in re.findall(r'<a href="/wiki/Category:[^"]+" title="Category:([^"]+)"', s)][:12]
    return {
        "title": title,
        "page": BASE + "/wiki/" + urllib.parse.quote(title.replace(" ", "_")),
        "license": lic[0] if lic else "",
        "license_url": link[0] if link else "",
        "author": clean(aut.group(1))[:120] if aut else "",
        "description": desc,
        "categories": cats,
        "size": [int(re.sub(r"\D", "", dims.group(1))), int(re.sub(r"\D", "", dims.group(2)))] if dims else None,
        "free_license_ok": ok,
        "hotlink": BASE + "/wiki/Special:FilePath/" + urllib.parse.quote(title[5:].replace(" ", "_")) + "?width=500",
    }

def get(title, out, maxw=500):
    from PIL import Image
    title = norm_title(title)
    name = title[5:]
    data = None
    fn = name.replace(" ", "_")
    import hashlib
    h = hashlib.md5(fn.encode("utf-8")).hexdigest()
    q = urllib.parse.quote(fn)
    # Wikimedia robot politikasi: yalnizca standart kucuk resim boyutlari (500/330/250), orijinal dosya indirilmez
    sizes = [w for w in (500, 330, 250) if w <= max(250, maxw)] or [250]
    data = None; err = None
    for tw in sizes:
        thumb = "https://upload.wikimedia.org/wikipedia/commons/thumb/%s/%s/%s/%dpx-%s%s" % (h[0], h[:2], q, tw, q, ".png" if fn.lower().endswith(".svg") else "")
        try:
            data = fetch(thumb, binary=True, tries=2); break
        except Exception as e:
            err = e
    if data is None:
        raise RuntimeError("Resim indirilemedi: %s" % err)
    svg_done = True
    if name.lower().endswith(".svg") and not svg_done:
        import cairosvg
        data = cairosvg.svg2png(bytestring=data, output_width=maxw * 2)
    im = Image.open(io.BytesIO(data))
    if getattr(im, "n_frames", 1) > 1: im.seek(0)
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA"); bg = Image.new("RGB", im.size, (255, 255, 255)); bg.paste(im, mask=im.split()[-1]); im = bg
    else:
        im = im.convert("RGB")
    if im.width > maxw: im = im.resize((maxw, round(im.height * maxw / im.width)), Image.LANCZOS)
    if im.height > 900: im = im.resize((round(im.width * 900 / im.height), 900), Image.LANCZOS)
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    im.save(out, "WEBP", quality=78, method=4)
    return {"out": out, "w": im.width, "h": im.height, "bytes": os.path.getsize(out)}

def sheet(out, titles, cell=250):
    from PIL import Image, ImageDraw
    ims = []
    for i, t in enumerate(titles):
        tmp = "/tmp/_sheet_%d.webp" % i
        try:
            get(t, tmp, cell); ims.append(Image.open(tmp).convert("RGB"))
        except Exception as e:
            ims.append(Image.new("RGB", (cell, cell), (60, 0, 0)))
    cols = min(4, len(ims)) or 1; rows = (len(ims) + cols - 1) // cols
    W = cols * (cell + 10) + 10; H = rows * (cell + 34) + 10
    sh = Image.new("RGB", (W, H), (20, 20, 24)); d = ImageDraw.Draw(sh)
    for i, im in enumerate(ims):
        im.thumbnail((cell, cell)); x = 10 + (i % cols) * (cell + 10); y = 10 + (i // cols) * (cell + 34)
        sh.paste(im, (x, y + 24)); d.rectangle([x, y, x + 30, y + 22], fill=(139, 92, 246)); d.text((x + 8, y + 5), str(i), fill=(255, 255, 255))
        d.text((x + 36, y + 5), titles[i][5:40], fill=(200, 200, 200))
    sh.save(out); return {"out": out, "n": len(ims)}

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "search": r = search(sys.argv[2])
    elif cmd == "info": r = info(sys.argv[2])
    elif cmd == "cat": r = cat(sys.argv[2])
    elif cmd == "sheet": r = sheet(sys.argv[2], sys.argv[3:])
    elif cmd == "get": r = get(sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 500)
    else: print(__doc__); sys.exit(1)
    print(json.dumps(r, ensure_ascii=False, indent=1))
