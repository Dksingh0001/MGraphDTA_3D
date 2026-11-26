from pathlib import Path

path = Path("index_multi_structure.html")
html = path.read_text(encoding="utf-8-sig")

html_anchor = '''        <div class="detail-card" style="flex: 1; display: flex; flex-direction: column;">'''

affinity_html = '''        <div class="detail-card" id="affinityCard">
          <h2>Binding Affinity Analysis</h2>
          <p id="affinityStatus" style="margin-top: 6px; color: var(--text-muted);">
            Loading affinity information...
          </p>
          <div id="affinityValues" style="display: none; margin-top: 14px;">
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 14px;">
              <div>
                <div style="font-size: 11px; color: var(--text-muted); text-transform: uppercase;">Experimental pKd</div>
                <div id="experimentalPkd" style="font-size: 21px; font-weight: 700; color: #34d399; font-family: 'JetBrains Mono';">-</div>
                <div id="experimentalKd" style="font-size: 12px; color: var(--text-muted);">-</div>
              </div>
              <div>
                <div style="font-size: 11px; color: var(--text-muted); text-transform: uppercase;">Predicted pKd</div>
                <div id="predictedPkd" style="font-size: 21px; font-weight: 700; color: #38bdf8; font-family: 'JetBrains Mono';">-</div>
                <div id="predictedKd" style="font-size: 12px; color: var(--text-muted);">-</div>
              </div>
            </div>
            <div style="margin-top: 14px; padding-top: 12px; border-top: 1px solid var(--border-color);">
              <div style="font-size: 11px; color: var(--text-muted); text-transform: uppercase;">Absolute pKd Difference</div>
              <div id="affinityDifference" style="font-size: 19px; font-weight: 700; font-family: 'JetBrains Mono';">-</div>
            </div>
            <p style="font-size: 11px; color: var(--text-muted); margin-top: 12px;">
              Experimental reference: Davis dataset, Imatinib + wild-type ABL1.
              The PDB shows the matching ABL1 kinase-domain region.
              Predicted value: your MGraphDTA checkpoint, epoch 91.
            </p>
          </div>
        </div>

'''

if html.count(html_anchor) != 1:
    raise RuntimeError("HTML insertion point not found exactly once. No changes made.")

js_anchor = '''  async function loadSingleStructure(pdbId) {'''

js_function = '''  async function renderAffinityPanel(pdbId) {
    const status = document.getElementById("affinityStatus");
    const values = document.getElementById("affinityValues");

    values.style.display = "none";

    if (pdbId !== "2HYY") {
      status.textContent = "A matching Davis experimental affinity has not yet been verified for this drug-target pair.";
      return;
    }

    try {
      const response = await fetch("affinity_prediction.json");
      if (!response.ok) throw new Error("Could not load affinity_prediction.json");

      const result = await response.json();

      document.getElementById("experimentalPkd").textContent =
        Number(result.experimental_pkd).toFixed(6);
      document.getElementById("experimentalKd").textContent =
        Number(result.experimental_kd_nm).toFixed(2) + " nM";

      document.getElementById("predictedPkd").textContent =
        Number(result.predicted_pkd).toFixed(6);
      document.getElementById("predictedKd").textContent =
        Number(result.predicted_kd_nm).toFixed(2) + " nM";

      document.getElementById("affinityDifference").textContent =
        Number(result.absolute_pkd_difference).toFixed(6);

      status.textContent = "Imatinib + ABL1 | Davis experimental reference vs MGraphDTA prediction";
      values.style.display = "block";
    } catch (error) {
      status.textContent = "Affinity data unavailable: " + error.message;
    }
  }

'''

if html.count(js_anchor) != 1:
    raise RuntimeError("JavaScript insertion point not found exactly once. No changes made.")

load_anchor = '''    document.getElementById("complexDesc").textContent = cfg.description;'''

if html.count(load_anchor) != 1:
    raise RuntimeError("Structure loading anchor not found exactly once. No changes made.")

html = html.replace(html_anchor, affinity_html + html_anchor, 1)
html = html.replace(js_anchor, js_function + js_anchor, 1)
html = html.replace(
    load_anchor,
    load_anchor + '\\n    renderAffinityPanel(pdbId);',
    1
)

path.write_text(html, encoding="utf-8-sig")
print("SUCCESS: Affinity panel added.")
print("Updated:", path.resolve())
