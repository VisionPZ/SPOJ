#!/usr/bin/env python3
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

CODON_TABLE = {
    "UUU": "Phe", "UUC": "Phe", "UUA": "Leu", "UUG": "Leu",
    "UCU": "Ser", "UCC": "Ser", "UCA": "Ser", "UCG": "Ser",
    "UAU": "Tyr", "UAC": "Tyr", "UAA": None, "UAG": None,
    "UGU": "Cys", "UGC": "Cys", "UGA": None, "UGG": "Trp",
    "CUU": "Leu", "CUC": "Leu", "CUA": "Leu", "CUG": "Leu",
    "CCU": "Pro", "CCC": "Pro", "CCA": "Pro", "CCG": "Pro",
    "CAU": "His", "CAC": "His", "CAA": "Gln", "CAG": "Gln",
    "CGU": "Arg", "CGC": "Arg", "CGA": "Arg", "CGG": "Arg",
    "AUU": "Ile", "AUC": "Ile", "AUA": "Ile", "AUG": "Met",
    "ACU": "Thr", "ACC": "Thr", "ACA": "Thr", "ACG": "Thr",
    "AAU": "Asn", "AAC": "Asn", "AAA": "Lys", "AAG": "Lys",
    "AGU": "Ser", "AGC": "Ser", "AGA": "Arg", "AGG": "Arg",
    "GUU": "Val", "GUC": "Val", "GUA": "Val", "GUG": "Val",
    "GCU": "Ala", "GCC": "Ala", "GCA": "Ala", "GCG": "Ala",
    "GAU": "Asp", "GAC": "Asp", "GAA": "Glu", "GAG": "Glu",
    "GGU": "Gly", "GGC": "Gly", "GGA": "Gly", "GGG": "Gly",
}
STOPS = {"UAA", "UAG", "UGA"}
COMPLEMENT = {"A": "T", "T": "A", "C": "G", "G": "C"}
NO_PROTEIN = "*** No translatable DNA found ***"
MAX_LINE = 255


def reverse_complement(sequence):
    return "".join(COMPLEMENT[base] for base in reversed(sequence))


def translate_rna(rna):
    start = rna.find("AUG")
    if start < 0:
        return None
    amino_acids = []
    position = start + 3
    while position + 3 <= len(rna):
        codon = rna[position:position + 3]
        if codon in STOPS:
            return "-".join(amino_acids) if amino_acids else None
        amino = CODON_TABLE.get(codon)
        if amino is None:
            return None
        amino_acids.append(amino)
        position += 3
    return None


def translate(strand):
    orientations = (
        strand,
        strand[::-1],
        reverse_complement(strand),
        "".join(COMPLEMENT[base] for base in strand),
    )
    for candidate in orientations:
        protein = translate_rna(candidate.replace("T", "U"))
        if protein:
            return protein
    return None


def oracle(text):
    answers = []
    for line in text.splitlines():
        strand = line.rstrip("\r\n")
        if strand == "*":
            break
        protein = translate(strand)
        answers.append(protein if protein else NO_PROTEIN)
    return "\n".join(answers) + "\n"


def strand_block(strands):
    return "".join(strand + "\n" for strand in strands) + "*\n"


def make_orf(rng, count, flank=0, alphabet="ACGT"):
    codons = [codon for codon, amino in CODON_TABLE.items() if amino]
    text = "AUG" + "".join(rng.choice(codons) for _ in range(count))
    text += rng.choice(sorted(STOPS))
    text = text.replace("U", "T")
    if flank:
        text = "".join(rng.choice(alphabet) for _ in range(flank)) + text
        text += "".join(rng.choice(alphabet) for _ in range(flank))
    return text


def mandatory_orf(rng, count):
    codons = ["GCT", "GCA", "GCG", "GCC"]
    return "ATG" + "".join(rng.choice(codons) for _ in range(count)) + "TGA"


def random_block(rng, count):
    strands = []
    while len(strands) < count:
        choice = rng.random()
        if choice < 0.45:
            strands.append(make_orf(rng, rng.randint(1, 30), rng.randint(0, 40)))
        elif choice < 0.7:
            length = rng.randint(1, MAX_LINE)
            strands.append("".join(rng.choice("ACGT") for _ in range(length)))
        else:
            length = rng.randint(1, MAX_LINE)
            strand = "".join(rng.choice("ACGT") for _ in range(length))
            if rng.random() < 0.5:
                strand = reverse_complement(strand)
            strands.append(strand)
    return strand_block(strands)


def exhaustive_blocks():
    bases = "ACGT"
    for length in range(1, 5):
        total = 4 ** length
        for start in range(0, total, 64):
            group = []
            for value in range(start, min(start + 64, total)):
                digits = []
                current = value
                for _ in range(length):
                    digits.append(bases[current % 4])
                    current //= 4
                group.append("".join(reversed(digits)))
            yield f"l{length}_{start:03d}", strand_block(group)


assert oracle("ATACTCGTAATTCACTCC\n*\n") == "Ser-Ile-Lys\n"
assert oracle("ATGATGATGGCTTGA\n*\n") == "Met-Met-Ala\n"
assert oracle("ATGTAATGA\n*\n") == NO_PROTEIN + "\n"
assert oracle("AAAA\n*\n") == NO_PROTEIN + "\n"
assert oracle("ATGTAA\n*\n") == NO_PROTEIN + "\n"

adversarial_protein = mandatory_orf(random.Random(21), 80)
max_input_protein = mandatory_orf(random.Random(31), 82)
max_output_protein = mandatory_orf(random.Random(41), 82)
state_protein = mandatory_orf(random.Random(51), 70)
numeric_protein = mandatory_orf(random.Random(61), 75)

MAX_INPUT_TEXT = strand_block([max_input_protein] * 400)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT_TEXT)
MAX_OUTPUT_TEXT = strand_block([max_output_protein] * 700)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT_TEXT)

suite = Suite("DNA", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT_TEXT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample("""ATACTCGTAATTCACTCC
CACCTGTACACAGAGGTAACTTAG
TTAATACGACATAATTAT
GCCTTGATATGGAGAACTCATTAGATA
AAGTGTATGTTGAATTATATAAAACGGGCATGA
ATGATGATGGCTTGA
*
""")
suite.add_many("02_tiny", [
    strand_block(["A"]),
    strand_block(["ATG"]),
    strand_block(["TAA"]),
    strand_block(["ATGTAA"]),
    strand_block(["ATG", "TAA", "TGA"]),
    strand_block(["AAAA", "CCCC", "GGGG", "TTTT"]),
])
long_protein = mandatory_orf(random.Random(11), 82)
suite.add_many("03_boundary", [
    strand_block(["A" * MAX_LINE]),
    strand_block([("ACGT" * 70)[:MAX_LINE]]),
    strand_block([long_protein]),
    strand_block([long_protein + "A"]),
    strand_block([("ATG" + "GCT" * 83)[:MAX_LINE]]),
    strand_block(["ATG" + "GCT" * 81 + "TAA"]),
])
suite.add_many("04_structured", [
    strand_block(["ATG" + "GCT" * 10 + "TGA"] * 20),
    strand_block(["A" * 60, "C" * 60, "G" * 60, "T" * 60]),
    strand_block([reverse_complement(make_orf(random.Random(12), 8))]),
    strand_block([make_orf(random.Random(13), 8)[::-1]]),
    strand_block(["ATGGCTTGATGGCTTGATGGCTTGA"] * 8),
])
suite.add_many("05_adversarial", [
    strand_block([adversarial_protein]),
    strand_block(["ATG" + "GCT" * 60 + "TGA" + "GCT" * 10]),
    strand_block(["CG" * 60 + "ATG" + "TAA"]),
    strand_block(["ATG" + "TAA" * 40]),
    strand_block(["TGA" * 40 + "ATG" + "GCT" * 20 + "TGA"]),
])
suite.random_cases(random_block, seeds=32, per_seed=60)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "lines", MAX_INPUT_TEXT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "lines", MAX_OUTPUT_TEXT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "ATACTCGTAATTCACTCC\r\nATGATGATGGCTTGA\r\n*\r\n",
    "ATACTCGTAATTCACTCC\nATGATGATGGCTTGA\n*",
])
suite.add_many("11_state", [
    strand_block(["ATACTCGTAATTCACTCC"] * 30),
    strand_block((["ATACTCGTAATTCACTCC", "AAAA"] * 15)),
    strand_block([state_protein, "ATG", state_protein, "TAA"] * 10),
])
suite.add_many("12_numeric", [
    strand_block([numeric_protein, "A" * MAX_LINE, "ATG" + "GCT" * 81 + "TGA"]),
    strand_block(["ATG" + "TAA" * 40, numeric_protein]),
])

suite.add("13_long_run", "many_lines", strand_block([max_input_protein[1:]] * 400))
suite.add("14_extreme", "combined_maximum",
          strand_block([max_output_protein] * 350 + [max_input_protein] * 50))
suite.add("15_envelope", "no_final_newline", "ATACTCGTAATTCACTCC\nATGATGATGGCTTGA\n*", raw=True)
suite.add("15_envelope", "tabs_crlf", "ATGATGATGGCTTGA\r\nATACTCGTAATTCACTCC\r\n*\r\n", raw=True)
suite.add("15_envelope", "blank_lines_between", "ATACTCGTAATTCACTCC\n\n\nATGATGATGGCTTGA\n*\n")
suite.skip("16_recursion",
           "the translation is four flat loops over a short strand with no recursion")
suite.skip("17_memory",
           "each line uses two 512-byte buffers and a 512-byte protein buffer, far below the limit")
suite.skip("18_precision",
           "the output is a protein name string with no numeric rounding at all")
suite.skip("19_collision",
           "the codon lookup is a chain of character comparisons, not a hash container")
suite.skip("20_heuristic_trap",
           "all four strand orientations are tried in turn and the first valid protein is reported")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
