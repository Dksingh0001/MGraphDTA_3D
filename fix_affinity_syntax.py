from pathlib import Path

p = Path("index_multi_structure.html")
html = p.read_text(encoding="utf-8-sig")

old = r'cfg.description;\n    renderAffinityPanel(pdbId);'
new = 'cfg.description;\n    renderAffinityPanel(pdbId);'

if html.count(old) != 1:
    raise SystemExit("Expected broken line not found exactly once. No changes made.")

html = html.replace(old, new, 1)
p.write_text(html, encoding="utf-8-sig")

print("SUCCESS: JavaScript line break corrected.")
