from pathlib import Path
import textwrap

path = Path("index_multi_structure.html")
html = path.read_text(encoding="utf-8-sig")

aff_start_marker = '        <div class="detail-card" id="affinityCard">'
contact_start_marker = '        <div class="detail-card" style="flex: 1; display: flex; flex-direction: column;">'
paragraph_marker = '          <p>Click any residue to highlight it in cyan and center 3D camera.</p>'

# Locate the existing affinity card.
aff_start = html.find(aff_start_marker)
if aff_start == -1:
    raise SystemExit("Affinity card not found. No changes made.")

contact_start = html.find(contact_start_marker, aff_start)
if contact_start == -1:
    raise SystemExit("Contact card not found. No changes made.")

# Extract the existing affinity card.
aff_block = html[aff_start:contact_start].rstrip()

# Remove it from its current position.
html = html[:aff_start] + html[contact_start:]

# Change its outer wrapper to a compact embedded panel.
aff_block = aff_block.replace(
    '<div class="detail-card" id="affinityCard">',
    '<div id="affinityCard" style="margin-top:16px; margin-bottom:16px; padding:14px; border:1px solid var(--border-color); border-radius:var(--radius-lg); background:var(--bg-card);">',
    1
)

# Find the residue-contact introduction.
paragraph_pos = html.find(paragraph_marker)
if paragraph_pos == -1:
    raise SystemExit("Contact introduction not found. No changes made.")

paragraph_end = paragraph_pos + len(paragraph_marker)

# Insert the existing affinity panel immediately after the introduction.
embedded_block = "\n\n" + textwrap.indent(aff_block.strip(), "  ")
html = html[:paragraph_end] + embedded_block + html[paragraph_end:]

path.write_text(html, encoding="utf-8-sig")

print("SUCCESS: Existing affinity panel moved inside Geometric Residue Contacts.")
print("Original affinity values and JavaScript IDs preserved.")
