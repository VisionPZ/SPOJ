#!/usr/bin/env python3
import pathlib
import random
import re

ROOT = pathlib.Path(__file__).resolve().parent
ALPHABET = "abcdefghijklmnopqrstuvwxyz"


def oracle_line(line):
    names = re.findall(r'"([^"]*)"', line)
    codes = []
    for store_index, name in enumerate(names):
        letters = [ch.lower() for ch in name if "a" <= ch.lower() <= "z"]
        letter_count = len(letters)
        alphabet_sum = sum(ALPHABET.index(ch) for ch in letters)
        triangular_sum = letter_count * (letter_count - 1) // 2
        codes.append(str(alphabet_sum + triangular_sum + store_index * letter_count))
    return "{" + ",".join(codes) + "}"


def brute_line(line):
    names = re.findall(r'"([^"]*)"', line)
    codes = []
    for store_index, name in enumerate(names):
        filtered = [ch.lower() for ch in name if ch not in ("ñ", "Ñ") and ch.isascii() and ch.isalpha()]
        total = 0
        for letter_index, ch in enumerate(filtered):
            total += (ord(ch) - ord("a")) + letter_index + store_index
        codes.append(str(total))
    return "{" + ",".join(codes) + "}"


def oracle(text):
    answers = []
    for raw_line in text.splitlines():
        if "{" in raw_line and "}" in raw_line:
            answers.append(oracle_line(raw_line))
    return "\n".join(answers) + ("\n" if answers else "")


assert oracle_line('{"CBA", "DDD"}') == "{6,15}"
assert oracle_line('{"Exito", "Carulla", "Andes"}') == "{78,89,58}"
assert oracle_line('{"Sutimax", "Remonx", "Gaming"}') == "{121,104,72}"
assert oracle_line('{"AAA"}') == "{3}"
assert oracle_line('{"Buñuelos", "Bigos", "Frisby"}') == brute_line('{"Buñuelos", "Bigos", "Frisby"}')


def format_array(words, compact=False):
    sep = "," if compact else ", "
    return "{" + sep.join(f'"{w}"' for w in words) + "}"


def write_case(name, input_text, output_text=None):
    if output_text is None:
        output_text = oracle(input_text)
    (ROOT / "in" / f"{name}.txt").write_text(input_text, encoding="utf-8")
    (ROOT / "out" / f"{name}.out").write_text(output_text, encoding="utf-8")


def build():
    (ROOT / "in").mkdir(exist_ok=True)
    (ROOT / "out").mkdir(exist_ok=True)

    sample_in = (
        '{"CBA", "DDD"}\n'
        '{"Exito", "Carulla", "Andes"}\n'
        '{"Sutimax", "Remonx", "Gaming"}\n'
        '{"AAA"}\n'
    )
    sample_out = (
        "{6,15}\n"
        "{78,89,58}\n"
        "{121,104,72}\n"
        "{3}\n"
    )
    assert oracle(sample_in) == sample_out
    write_case("1_sample", sample_in, sample_out)

    edge_lines = [
        '{"A"}',
        '{"Z"}',
        '{"a", "z"}',
        "{}",
        '{""}',
        '{"ñ", "Ññ", "AñB"}',
        '{"Buñuelos", "Bigos", "Frisby"}',
        '{"ExiTo", "CaRuLla", "AndesTres", "Asturas"}',
        '{"Exito", "Carulla", "Andesw"}',
        '{"Alpha","Beta","Gamma","Delta"}',
    ]
    for line in edge_lines:
        assert oracle_line(line) == brute_line(line)
    write_case("2_edges", "\n".join(edge_lines) + "\n")

    wide_lines = [
        format_array(["A" * 600]),
        format_array(["Z" * 600]),
        format_array(["ñA" * 300, "zÑ" * 300]),
        format_array(["Store" + ("x" * (k % 15 + 1)) for k in range(250)]),
        format_array(["ABCDEFGHIJKLMNOPQRSTUVWXYZ" * 10 for _ in range(40)]),
    ]
    write_case("3_wide", "\n".join(wide_lines) + "\n")

    rng = random.Random(20261129)
    alphabet_mix = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
    random_lines = []
    for _ in range(400):
        store_count = rng.randint(1, 20)
        words = []
        for _ in range(store_count):
            length = rng.randint(1, 25)
            chars = [rng.choice(alphabet_mix) for _ in range(length)]
            if rng.random() < 0.25:
                chars.insert(rng.randint(0, len(chars)), rng.choice(["ñ", "Ñ"]))
            words.append("".join(chars))
        random_lines.append(format_array(words, compact=(rng.random() < 0.3)))
    write_case("4_random", "\n".join(random_lines) + "\n")

    io_lines = []
    for row in range(8000):
        words = [
            alphabet_mix[(row + col * 7 + ch) % 52]
            + alphabet_mix[(row * 3 + col + ch * 5) % 52] * 7
            for col in range(12)
            for ch in (col % 3,)
        ]
        io_lines.append(format_array(words))
    write_case("5_io", "\n".join(io_lines) + "\n")


if __name__ == "__main__":
    build()
