# Regression gate (permanent, 2026-12-23)
push/PR: --local . ; workflow_dispatch: --live --download-pdfs.
FAIL: 68 packs/sitemap79/image no vehicles/ads.txt/no Drive hrefs AND any
vehicles modal entry, vehicles-coloring-pages mention, Drive file URL, or
data-pack=vehicles in homepage/app.js/any html/js. #pack=vehicles must not trigger.
Deploy rule: scripted idempotent patches with asserts only; never whole-file
overwrite from old baseline; never delete .github/ (only the temp deploy workflow).
