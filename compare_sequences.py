import os
import sys

os.chdir(r"D:\MGraphDTA")
sys.path.insert(0, r"D:\MGraphDTA")

from src.dataset import prepare_davis_tables
from Bio.PDB import PDBParser, PPBuilder
from Bio.Align import PairwiseAligner

df = prepare_davis_tables()["all"]

target = df[
    (df.drug_id.astype(str) == "5291") &
    (df.target_id == "ABL1")
].iloc[0].target_sequence

structure = PDBParser(QUIET=True).get_structure(
    "p", r"D:\MGraphDTA_3D\structures\2HYY.pdb"
)

pp = PPBuilder()
aligner = PairwiseAligner()
aligner.mode = "local"
aligner.match_score = 2
aligner.mismatch_score = -1
aligner.open_gap_score = -5
aligner.extend_gap_score = -0.5

print("Davis ABL1 length:", len(target))

for chain in structure[0]:
    sequence = "".join(
        str(peptide.get_sequence())
        for peptide in pp.build_peptides(chain)
    )

    if not sequence:
        continue

    alignment = aligner.align(target, sequence)[0]
    counts = alignment.counts()
    aligned = counts.identities + counts.mismatches

    print(
        f"Chain {chain.id}: length={len(sequence)}, "
        f"identities={counts.identities}, aligned={aligned}, "
        f"identity={100 * counts.identities / max(1, aligned):.2f}%, "
        f"PDB coverage={100 * aligned / len(sequence):.2f}%"
    )
