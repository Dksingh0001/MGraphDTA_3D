import os
import sys
import json
from pathlib import Path

import torch
from torch_geometric.data import Data

os.chdir(r"D:\MGraphDTA")
sys.path.insert(0, r"D:\MGraphDTA")

from src.dataset import prepare_davis_tables
from src.preprocessing import smiles_to_mol, extract_graph_structure, preprocess_protein
from src.models.mgraphdta import MGraphDTA
from src.train import load_checkpoint

# --------------------------------------------------
# Configuration
# --------------------------------------------------
CHECKPOINT = Path("checkpoints/mgraphdta_best.pt")
OUTPUT = Path(r"D:\MGraphDTA_3D\affinity_prediction.json")

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# --------------------------------------------------
# Load exact Davis Imatinib + wild-type ABL1 record
# --------------------------------------------------
df = prepare_davis_tables()["all"]

matches = df[
    (df["drug_id"].astype(str) == "5291") &
    (df["target_id"] == "ABL1")
]

if len(matches) != 1:
    raise RuntimeError(f"Expected exactly one Davis record, found {len(matches)}")

record = matches.iloc[0]

smiles = record["compound_iso_smiles"]
sequence = record["target_sequence"]
experimental_pkd = float(record["affinity"])
experimental_kd_nm = float(record["affinity_kd"])

print("Drug: Imatinib")
print("Davis drug ID:", record["drug_id"])
print("Target: ABL1")
print("Protein sequence length:", len(sequence))
print("Experimental Kd (nM):", experimental_kd_nm)
print("Experimental pKd:", experimental_pkd)

# --------------------------------------------------
# Reproduce training preprocessing
# --------------------------------------------------
mol = smiles_to_mol(smiles)
graph = extract_graph_structure(mol)

protein_tensor, original_length = preprocess_protein(
    sequence, max_length=1200
)

data = Data(
    x=graph["x"],
    edge_index=graph["edge_index"],
    target=protein_tensor.unsqueeze(0),
)

print("\nInput verification:")
print("Atoms:", graph["num_atoms"])
print("Bonds:", graph["num_bonds"])
print("Atom feature shape:", tuple(graph["x"].shape))
print("Edge index shape:", tuple(graph["edge_index"].shape))
print("Protein tensor shape:", tuple(protein_tensor.shape))
print("Original protein length:", original_length)

# --------------------------------------------------
# Load trained checkpoint
# --------------------------------------------------
if not CHECKPOINT.exists():
    raise FileNotFoundError(CHECKPOINT)

model = MGraphDTA()
checkpoint = load_checkpoint(
    CHECKPOINT,
    model,
    device=DEVICE,
)

model.eval()

# --------------------------------------------------
# Predict pKd
# --------------------------------------------------
data = data.to(DEVICE)

with torch.inference_mode():
    prediction = float(model(data).reshape(-1)[0].item())

difference = abs(prediction - experimental_pkd)

predicted_kd_nm = 10 ** (9 - prediction)

print("\n========== AFFINITY RESULTS ==========")
print(f"Experimental pKd : {experimental_pkd:.6f}")
print(f"Predicted pKd    : {prediction:.6f}")
print(f"Absolute difference: {difference:.6f}")
print(f"Predicted Kd     : {predicted_kd_nm:.6f} nM")
print("Checkpoint epoch :", checkpoint.get("epoch", "Not recorded"))
print("Device           :", DEVICE)

# --------------------------------------------------
# Save results for the 3D viewer
# --------------------------------------------------
result = {
    "pdb_id": "2HYY",
    "drug": "Imatinib",
    "drug_id": "5291",
    "target": "ABL1",
    "protein_sequence_length": len(sequence),
    "experimental_kd_nm": experimental_kd_nm,
    "experimental_pkd": experimental_pkd,
    "predicted_pkd": prediction,
    "predicted_kd_nm": predicted_kd_nm,
    "absolute_pkd_difference": difference,
    "checkpoint": str(CHECKPOINT),
    "checkpoint_epoch": checkpoint.get("epoch"),
    "device": str(DEVICE),
    "atom_feature_dimension": int(graph["x"].shape[1]),
    "model_input_sequence_length": int(protein_tensor.shape[0]),
    "prediction_status": "completed"
}

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
OUTPUT.write_text(json.dumps(result, indent=4), encoding="utf-8")

print("\nSaved viewer data to:", OUTPUT)
