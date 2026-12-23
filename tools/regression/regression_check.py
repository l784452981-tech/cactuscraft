#!/usr/bin/env python3
"""Cactuscraft deploy regression gate. Usage:
  regression_check.py --local DIR [--manifest CSV]   # pre-deploy, on repo tree
  regression_check.py --live [--manifest CSV] [--download-pdfs]  # post-deploy
Exit 1 on any FAIL. Invariants updated 2026-12-23 (hide New Year Vol.9,
approved plan B, reversible): 67 public packs, Vehicles + New Year Vol.9
hidden (homepage-unlinked, noindex, out of both sitemaps, URL/PDF kept),
no Drive download hrefs, site /pdfs/ direct links, sitemap78,
image-sitemap without vehicles/vol9, ads.txt, no Adsterra/Cuty code."""
import argparse, csv, hashlib, os, re, subprocess, sys, urllib.request

BASE = "https://cactuscraft.art"
HIDDEN = ["vehicles-coloring-pages", "new-year-vol9-coloring-pages"]
def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "CactuscraftRegression/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r: return r.status, r.read()
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--local"); ap.add_argument("--live", action="store_true")
    ap.add_argument("--manifest", default=os.path.join(os.path.dirname(__file__), "67-pack-manifest.csv"))
    ap.add_argument("--download-pdfs", action="store_true"); ap.add_argument("--out")
    a = ap.parse_args(); rows = list(csv.DictReader(open(a.manifest))); fails = []; notes = []
    assert len(rows) == 67, len(rows)
    assert not any("new-year-vol9" in r["detail_url"] or "vehicles" in r["detail_url"] for r in rows)
    def get(path):
        if a.live:
            s, b = fetch(BASE + path); return b.decode("utf-8", "ignore")
        p = os.path.join(a.local, path.strip("/"), "index.html") if path.endswith("/") and path != "/" else os.path.join(a.local, path.strip("/") or "index.html")
        return open(p, encoding="utf-8", errors="ignore").read() if os.path.exists(p) else ""
    home = get("/")
    for slug in HIDDEN:
        if f'href="/{slug}' in home or f'href="{BASE}/{slug}' in home: fails.append(f"hidden {slug} linked on homepage")
        elif slug in home: notes.append(f"WARN homepage source mentions {slug} (not a rendered link)")
    cards = re.findall(r'<article class="card" data-series="[^"]*" data-category="([^"]+)" data-sub="([^"]+)"', home)
    if cards and len(cards) != 67: fails.append(f"homepage cards={len(cards)} !=67")
    if 'href="https://drive.google.com' in home: fails.append("homepage Drive download href")
    for bad in ["adsterra", "cuty.io"]:
        if bad in home.lower(): fails.append(f"homepage contains {bad}")
    sm = get("/sitemap.xml"); urls = re.findall(r"<loc>([^<]+)</loc>", sm)
    if len(urls) != 78: fails.append(f"sitemap urls={len(urls)} !=78")
    for slug in HIDDEN:
        if slug in sm: fails.append(f"hidden {slug} in sitemap")
    ism = get("/image-sitemap.xml")
    for slug in HIDDEN:
        if slug in ism: fails.append(f"hidden {slug} in image-sitemap")
    ads = get("/ads.txt")
    if "pub-7607302909382285" not in ads: fails.append("ads.txt publisher mismatch")
    # Hidden detail pages: still reachable, noindex,follow, direct PDF kept.
    for slug in HIDDEN:
        try:
            html = get(f"/{slug}/")
            if not html: fails.append(f"hidden {slug} detail page missing (must stay reachable)"); continue
            if not re.search(r'<meta name="robots" content="noindex,\s*follow"', html):
                fails.append(f"hidden {slug} missing robots noindex,follow")
            if not re.search(r'href="[^"]*/pdfs/[^"]+\.pdf"', html):
                fails.append(f"hidden {slug} direct /pdfs/ href missing")
        except Exception as e: fails.append(f"hidden {slug} detail fetch {e}")
    pdf_results = []
    for r in rows:
        slug = r["detail_url"].replace(BASE, "")
        try: html = get(slug)
        except Exception as e: fails.append(f"{r['title']} detail fetch {e}"); continue
        if 'href="https://drive.google.com' in html: fails.append(f"{r['title']} Drive download href REGRESSION")
        if r["expected_pdf"] not in html and r["expected_pdf"].replace(BASE, "") not in html:
            fails.append(f"{r['title']} expected PDF href missing")
        if a.live and a.download_pdfs:
            try:
                s, b = fetch(r["expected_pdf"])
                ok = b[:4] == b"%PDF"; pages = None; sz = None
                if ok:
                    p = subprocess.run(["pdfinfo", "-"], input=b, capture_output=True)
                    m = re.search(rb"Pages:\s+(\d+)", p.stdout); pages = int(m.group(1)) if m else None
                    sz = re.search(rb"Page size:\s+([\d.]+) x ([\d.]+)", p.stdout)
                pdf_results.append([r["title"], r["expected_pdf"], s, len(b), hashlib.sha256(b).hexdigest()[:16], pages,
                                    f"{sz.group(1).decode()}x{sz.group(2).decode()}" if ok and sz else ""])
                if not ok or pages != 10: fails.append(f"{r['title']} PDF pages={pages} magic={ok}")
            except Exception as e: fails.append(f"{r['title']} PDF download {e}")
    if a.out and pdf_results:
        with open(a.out, "w", newline="") as f:
            w = csv.writer(f); w.writerow(["title", "pdf_url", "http", "bytes", "sha256_16", "pages", "page_size_pt"]); w.writerows(pdf_results)
    print(f"packs={len(rows)} sitemap={len(urls)} pdfs_downloaded={len(pdf_results)}")
    for n in notes: print(n)
    for f in fails: print("FAIL", f)
    print("REGRESSION FAIL" if fails else "REGRESSION PASS")
    sys.exit(1 if fails else 0)
if __name__ == "__main__": main()
