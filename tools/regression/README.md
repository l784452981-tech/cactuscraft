# Deploy regression gate

Pre-deploy / CI: `python3 tools/regression/regression_check.py --local .`
Post-deploy: `python3 tools/regression/regression_check.py --live --download-pdfs`
Any FAIL blocks deploy/completion. No whole-file overwrite of fixed pages; patches scripted, idempotent, asserted. Update manifest+sitemap expectation when packs added, explained in report.
