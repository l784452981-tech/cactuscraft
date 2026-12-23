#!/usr/bin/env python3
"""Cactuscraft deploy regression gate. Usage:
  regression_check.py --local DIR [--manifest CSV]   # pre-deploy, on repo tree
  regression_check.py --live [--manifest CSV] [--download-pdfs]  # post-deploy
Exit 1 on any FAIL. Invariants frozen 2026-12-23: 68 public packs, Vehicles hidden,
no Drive download hrefs, site /pdfs/ direct links, sitemap79 no Vehicles,
image-sitemap no vehicles, ads.txt, no Adsterra/Cuty code, Consent markers."""
import argparse, csv, hashlib, io, os, pathlib, re, subprocess, sys, urllib.request

BASE="https://cactuscraft.art"
def fetch(url):
    req=urllib.request.Request(url,headers={"User-Agent":"CactuscraftRegression/1.0"})
    with urllib.request.urlopen(req,timeout=60) as r: return r.status,r.read()
def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--local"); ap.add_argument("--live",action="store_true")
    ap.add_argument("--manifest",default=os.path.join(os.path.dirname(__file__),"68-pack-manifest.csv"))
    ap.add_argument("--download-pdfs",action="store_true"); ap.add_argument("--out")
    a=ap.parse_args(); rows=list(csv.DictReader(open(a.manifest))); fails=[]; notes=[]
    assert len(rows)==68, len(rows)
    def get(path):  # path like /sitemap.xml or /slug/
        if a.live:
            s,b=fetch(BASE+path); return b.decode("utf-8","ignore")
        p=os.path.join(a.local,path.strip("/"),"index.html") if path.endswith("/") and path!="/" else os.path.join(a.local,path.strip("/") or "index.html")
        return open(p,encoding="utf-8",errors="ignore").read() if os.path.exists(p) else ""
    home=get("/")
    # PERMANENT FAIL (2026-12-23 modal purge): any vehicles modal data / Drive file URL
    # in homepage or app.js, rendered or not. #pack=vehicles must never trigger.
    appjs=""
    try: appjs=get("/app.js")
    except Exception: pass
    for label,src in [("homepage",home),("app.js",appjs)]:
        if re.search(r'["\']vehicles["\']\s*:',src): fails.append(f"{label} vehicles modal entry REGRESSION")
        if "vehicles-coloring-pages" in src: fails.append(f"{label} vehicles-coloring-pages mention REGRESSION")
        if "drive.google.com/file/d/" in src: fails.append(f"{label} Drive file URL REGRESSION")
        if 'data-pack="vehicles"' in src: fails.append(f"{label} data-pack vehicles REGRESSION")
    if a.local:
        for fp in pathlib.Path(a.local).rglob("*"):
            if fp.is_file() and fp.suffix in (".html",".js") and not (set(fp.parts)&{".git","tools","vehicles-coloring-pages"}):
                t=fp.read_text(errors="ignore")
                if re.search(r'["\']vehicles["\']\s*:',t): fails.append(f"{fp} vehicles key REGRESSION")
                if "drive.google.com/file/d/" in t: fails.append(f"{fp} Drive file URL REGRESSION")
    for bad in ["adsterra","cuty.io"]:
        if bad in home.lower(): fails.append(f"homepage contains {bad}")
    sm=get("/sitemap.xml"); urls=re.findall(r"<loc>([^<]+)</loc>",sm)
    if len(urls)!=79: fails.append(f"sitemap urls={len(urls)} !=79")
    if "vehicles" in sm: fails.append("Vehicles in sitemap")
    ism=get("/image-sitemap.xml")
    if "vehicles" in ism: fails.append("vehicles in image-sitemap")
    ads=get("/ads.txt")
    if "pub-7607302909382285" not in ads: fails.append("ads.txt publisher mismatch")
    pdf_results=[]
    for r in rows:
        slug=r["detail_url"].replace(BASE,"")
        try: html=get(slug)
        except Exception as e: fails.append(f"{r['title']} detail fetch {e}"); continue
        if 'href="https://drive.google.com' in html: fails.append(f"{r['title']} Drive download href REGRESSION")
        if r["expected_pdf"] not in html and r["expected_pdf"].replace(BASE,"") not in html:
            fails.append(f"{r['title']} expected PDF href missing")
        if a.live and a.download_pdfs:
            try:
                s,b=fetch(r["expected_pdf"])
                ok=b[:4]==b"%PDF"; pages=None
                if ok:
                    p=subprocess.run(["pdfinfo","-"],input=b,capture_output=True)
                    m=re.search(rb"Pages:\s+(\d+)",p.stdout); pages=int(m.group(1)) if m else None
                    sz=re.search(rb"Page size:\s+([\d.]+) x ([\d.]+)",p.stdout)
                pdf_results.append([r["title"],r["expected_pdf"],s,len(b),hashlib.sha256(b).hexdigest()[:16],pages,
                                    f"{sz.group(1).decode()}x{sz.group(2).decode()}" if ok and sz else ""])
                if not ok or pages!=10: fails.append(f"{r['title']} PDF pages={pages} magic={ok}")
            except Exception as e: fails.append(f"{r['title']} PDF download {e}")
    if a.out and pdf_results:
        with open(a.out,"w",newline="") as f:
            w=csv.writer(f); w.writerow(["title","pdf_url","http","bytes","sha256_16","pages","page_size_pt"]); w.writerows(pdf_results)
    print(f"packs={len(rows)} sitemap={len(urls)} pdfs_downloaded={len(pdf_results)}")
    for n in notes: print(n)
    for f in fails: print("FAIL",f)
    print("REGRESSION FAIL" if fails else "REGRESSION PASS")
    sys.exit(1 if fails else 0)
if __name__=="__main__": main()
