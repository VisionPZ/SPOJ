#!/usr/bin/env python3
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

SAMPLE = (
    "2\n"
    "10 0608\n"
    "Sastre,Carlos 030/64 736 666\n"
    "Voigt,Jens 07401-4498\n"
    "A Winokurow 0289-334405\n"
    "Jan ULLRICH 089-77 98 00 9\n"
    "089/779 8009 Ullrich,Jan\n"
    "LANCE Armstrong 0608 / 220 4 768 86\n"
    "Jan Ullrich 089/7798 005\n"
    "02 89 / 33 44 05 Contador,A\n"
    "ArmStrong,Lance 220476886\n"
    "Ullrich,JaN 0289 / 334405\n"
    "5 012\n"
    "Becker,Franz 1200344\n"
    "Becker,Boris 034/50005\n"
    "Boris Becker 012 / 50 005\n"
    "5000 5 Boris Becker\n"
    "Franz Beckenbauer 332323\n"
    " \n"
)

SAMPLE_OUT = (
    "4\n"
    "Lance Armstrong: 0608-220476886\n"
    "Carlos Sastre: 030-64736666\n"
    "Jan Ullrich: 089-7798005\n"
    "Jens Voigt: 07401-4498\n"
    "3\n"
    "Franz Beckenbauer: 012-332323\n"
    "Boris Becker: 012-50005\n"
    "Franz Becker: 012-1200344\n"
)

ALPHA = "abcdefghijklmnopqrstuvwxyz"


def norm_word(raw):
    letters = "".join(ch for ch in raw if ch.isalpha())
    return letters[:1].upper() + letters[1:].lower()


def parse_entry(line, home):
    stripped = line.strip()
    if stripped[0].isalpha():
        m = re.search(r"\d", stripped)
        name_part = stripped[:m.start()].strip()
        phone_part = stripped[m.start():].strip()
    else:
        m = re.search(r"[A-Za-z]", stripped)
        phone_part = stripped[:m.start()].strip()
        name_part = stripped[m.start():].strip()
    if "," in name_part:
        last_raw, first_raw = name_part.split(",", 1)
    else:
        first_raw, last_raw = name_part.split(None, 1)
    first_name = norm_word(first_raw)
    last_name = norm_word(last_raw)
    if "-" in phone_part or "/" in phone_part:
        parts = re.split(r"[-/]", phone_part, maxsplit=1)
        area = "".join(ch for ch in parts[0] if ch.isdigit())
        local = "".join(ch for ch in parts[1] if ch.isdigit())
    else:
        area = home
        local = "".join(ch for ch in phone_part if ch.isdigit())
    return (last_name, first_name), f"{area}-{local}"


def oracle(text):
    lines = text.splitlines()
    idx = 0
    while idx < len(lines) and not lines[idx].strip():
        idx += 1
    t = int(lines[idx].strip())
    idx += 1
    out = []
    for _ in range(t):
        while idx < len(lines) and not lines[idx].strip():
            idx += 1
        header = lines[idx].strip().split()
        n = int(header[0])
        home = "".join(ch for ch in "".join(header[1:]) if ch.isdigit())
        idx += 1
        entries = []
        for _ in range(n):
            while idx < len(lines) and not lines[idx].strip():
                idx += 1
            entries.append(parse_entry(lines[idx], home))
            idx += 1
        owners = {}
        for person, phone in entries:
            owners.setdefault(phone, set()).add(person)
        bad_phones = {phone for phone, people in owners.items() if len(people) > 1}
        latest = {}
        for person, phone in entries:
            if phone not in bad_phones:
                latest[person] = phone
        sorted_people = sorted(latest.keys())
        out.append(str(len(sorted_people)))
        for last_name, first_name in sorted_people:
            out.append(f"{first_name} {last_name}: {latest[(last_name, first_name)]}")
    return "\n".join(out) + "\n"


def format_case(blocks):
    parts = [str(len(blocks))]
    for home, entries in blocks:
        parts.append(f"{len(entries)} {home}")
        parts.extend(entries)
    return "\n".join(parts) + "\n"


def index_word(idx, length):
    chars = []
    val = idx
    for _ in range(length):
        chars.append(ALPHA[val % 26])
        val //= 26
    chars.reverse()
    return "".join(chars)


def space_digits(s):
    return " ".join(s)


def mix_case(word, mode):
    if mode == 0:
        return word.lower()
    if mode == 1:
        return word.upper()
    if mode == 2:
        return "".join(ch.upper() if i % 2 == 0 else ch.lower() for i, ch in enumerate(word))
    return word[0].upper() + word[1:].lower()


def encode_entry(first, last, area, local, home, name_first, use_comma, sep_mode, space_phone):
    if use_comma:
        name_str = f"{last},{first}"
    else:
        name_str = f"{first} {last}"
    if space_phone:
        a_str = space_digits(area)
        l_str = space_digits(local)
        if sep_mode == 0:
            phone_str = f"{a_str} - {l_str}"
        elif sep_mode == 1:
            phone_str = f"{a_str} / {l_str}"
        else:
            phone_str = l_str
    else:
        if sep_mode == 0:
            phone_str = f"{area}-{local}"
        elif sep_mode == 1:
            phone_str = f"{area}/{local}"
        else:
            phone_str = local
    if name_first:
        return f"{name_str} {phone_str}"
    return f"{phone_str} {name_str}"


def rand_word(rng, lo=1, hi=20):
    n = rng.randint(lo, hi)
    return "".join(rng.choice(ALPHA) for _ in range(n))


def rand_digits(rng, lo=3, hi=10):
    n = rng.randint(lo, hi)
    return "".join(rng.choice("0123456789") for _ in range(n))


def rand_spaced_phone(rng, area, local, home):
    def sprinkle(s):
        out = []
        for i, ch in enumerate(s):
            out.append(ch)
            if i + 1 < len(s) and rng.random() < 0.35:
                out.append(" ")
        return "".join(out)
    use_home = (area == home and rng.random() < 0.5)
    if use_home:
        return sprinkle(local)
    sep = rng.choice(["-", "/"])
    sp_l = " " if rng.random() < 0.4 else ""
    sp_r = " " if rng.random() < 0.4 else ""
    return f"{sprinkle(area)}{sp_l}{sep}{sp_r}{sprinkle(local)}"


def make_random_block(rng, _per_seed):
    t = rng.randint(2, 6)
    blocks = []
    for _ in range(t):
        home = rand_digits(rng, 3, 10)
        n = rng.randint(1, 120)
        num_people = rng.randint(1, max(1, n // 2 + 1))
        num_phones = rng.randint(1, max(1, n // 2 + 1))
        people = [(rand_word(rng), rand_word(rng)) for _ in range(num_people)]
        phones = [(home if rng.random() < 0.35 else rand_digits(rng, 3, 10), rand_digits(rng, 3, 10)) for _ in range(num_phones)]
        entries = []
        for _ in range(n):
            f, l = rng.choice(people)
            f = mix_case(f, rng.randint(0, 3))
            l = mix_case(l, rng.randint(0, 3))
            a, loc = rng.choice(phones)
            phone_str = rand_spaced_phone(rng, a, loc, home)
            if rng.random() < 0.5:
                name_str = f"{l},{f}"
            else:
                name_str = f"{f} {l}"
            if rng.random() < 0.5:
                entries.append(f"{name_str} {phone_str}")
            else:
                entries.append(f"{phone_str} {name_str}")
        blocks.append((home, entries))
    return format_case(blocks)


def make_max_input_case():
    t = 49
    n = 999
    blocks = []
    for c in range(t):
        home = f"{c:010d}"
        entries = []
        for i in range(n):
            first = index_word(c * 1000 + i, 20)
            last = index_word(999999 - (c * 1000 + i), 20)
            area = f"{(c * 1000 + i) % 10000000000:010d}"
            local = f"{(i * 100000 + c) % 10000000000:010d}"
            entries.append(encode_entry(first, last, area, local, home, True, False, 1, True))
        blocks.append((home, entries))
    return format_case(blocks)


def make_max_output_case():
    t = 49
    n = 999
    blocks = []
    for c in range(t):
        home = f"{(c + 100):010d}"
        entries = []
        for i in range(n):
            first = index_word(100000 + c * 1000 + i, 20)
            last = index_word(200000 + c * 1000 + i, 20)
            area = f"{(c + 1) * 100000 + i:010d}"
            local = f"{9000000000 + c * 1000 + i:010d}"
            entries.append(encode_entry(first, last, area, local, home, (i % 2 == 0), (i % 3 == 0), (i % 2), False))
        blocks.append((home, entries))
    return format_case(blocks)


def make_long_run_case():
    rng = __import__("random").Random(20260777)
    blocks = []
    for c in range(49):
        home = f"{c:05d}"
        people = [(index_word(c * 400 + i, rng.randint(5, 20)), index_word(c * 400 + i + 17, rng.randint(5, 20))) for i in range(300)]
        phones = [(home if i % 4 == 0 else f"{(c * 500 + i):06d}", f"{(i * 97 + c):08d}") for i in range(280)]
        entries = []
        for i in range(999):
            f, l = people[i % len(people)] if i < 600 else rng.choice(people)
            f = mix_case(f, i % 4)
            l = mix_case(l, (i + 1) % 4)
            a, loc = rng.choice(phones)
            phone_str = rand_spaced_phone(rng, a, loc, home)
            name_str = f"{l},{f}" if (i % 2 == 0) else f"{f} {l}"
            entries.append(f"{name_str} {phone_str}" if (i % 3 != 0) else f"{phone_str} {name_str}")
        blocks.append((home, entries))
    return format_case(blocks)


def make_extreme_case():
    blocks = []
    for c in range(49):
        home = f"{9999999900 + c:010d}"
        entries = []
        for i in range(999):
            pid = i if i < 995 else (i - 995)
            first = index_word(500000 + c * 1000 + pid, 20)
            last = index_word(800000 - (c * 1000 + pid), 20)
            if i == 998:
                area = f"{5000000000 + c * 1000:010d}"
                local = f"{7000000000 + c * 1000:010d}"
            else:
                area = f"{5000000000 + c * 1000 + i:010d}"
                local = f"{7000000000 + c * 1000 + i:010d}"
            entries.append(encode_entry(mix_case(first, i % 4), mix_case(last, (i + 2) % 4), area, local, home, (i % 2 == 1), (i % 2 == 0), 0, True))
        blocks.append((home, entries))
    return format_case(blocks)


def make_memory_case():
    blocks = []
    for c in range(49):
        home = f"{c * 17:010d}"
        entries = []
        for i in range(999):
            first = mix_case(index_word(9000000 + c * 2000 + i, 20), 2)
            last = mix_case(index_word(90000000 - c * 2000 - i, 20), 1)
            area = f"{1000000000 + c * 10000 + i:010d}"
            local = f"{2000000000 + c * 10000 + i:010d}"
            entries.append(encode_entry(first, last, area, local, home, False, True, 1, False))
        blocks.append((home, entries))
    return format_case(blocks)


def make_collision_case():
    blocks = []
    for c in range(2):
        home = "0000000000"
        entries = []
        for i in range(999):
            tail = ALPHA[i % 26]
            mid = ALPHA[(i // 26) % 26]
            first = "a" * 18 + mid + tail
            last = "z" * 18 + tail + mid
            area = "000000000" + str(i % 10)
            local = f"{i // 10:010d}"
            entries.append(f"{first} {last} {area}/{local}")
        blocks.append((home, entries))
    return format_case(blocks)


def main():
    assert oracle(SAMPLE) == SAMPLE_OUT
    assert oracle("1\n2 012\nAlice Smith 111\nBob Jones 111\n") == "0\n"
    assert oracle("1\n3 012\nAlice Smith 111\nAlice Smith 222\nBob Jones 222\n") == "1\nAlice Smith: 012-111\n"
    assert oracle("1\n3 012\nAlice Smith 111\nAlice Smith 222\nAlice Smith 111\n") == "1\nAlice Smith: 012-111\n"

    max_in_text = make_max_input_case()
    max_out_text = make_max_output_case()
    max_in_bytes = len(max_in_text.encode("utf-8"))
    max_out_bytes = len(oracle(max_out_text).encode("utf-8"))

    suite = Suite(
        "PHONMESS",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=max_in_bytes,
        max_output_bytes=max_out_bytes,
    )
    suite.sample(SAMPLE)

    suite.add("02_tiny", "single_no_area", format_case([("012", ["a b 345"])]))
    suite.add("02_tiny", "single_with_dash", format_case([("012", ["987-654 Z,X"])]))
    suite.add("02_tiny", "single_with_slash", format_case([("012", ["987/654 x z"])]))
    suite.add("02_tiny", "all_conflict", format_case([("012", ["A B 123", "C D 123"])]))

    suite.add("03_boundary", "min_lengths", format_case([("000", ["A B 000"])]))
    suite.add("03_boundary", "max_lengths", format_case([("0123456789", [f"{'a'*20} {'b'*20} 9876543210/0123456789"])]))
    suite.add("03_boundary", "single_case_max_n", format_case([("012", [f"{index_word(i, 4)} {index_word(i + 50, 4)} 012/{i:05d}" for i in range(999)])]))
    suite.add("03_boundary", "max_t_min_n", format_case([(f"{i:03d}", [f"A B {i:03d}"]) for i in range(49)]))
    suite.add("03_boundary", "leading_zeros_distinguish", format_case([("001", [
        "Aa Bb 001/001",
        "Ac Bd 010/001",
        "Ae Bf 001/010",
        "Ag Bh 0001/001",
        "Ai Bj 001/0001",
        "Ak Bl 000/000",
    ])]))
    suite.add("03_boundary", "separator_boundary", format_case([("1234", [
        "Alice One 1234/567",
        "Bob Two 123/4567",
        "Cara Three 567",
    ])]))

    suite.add("04_structured", "already_sorted", format_case([("100", [f"{index_word(i, 3)} {index_word(i, 3)} 100/{i:04d}" for i in range(40)])]))
    suite.add("04_structured", "reverse_sorted", format_case([("100", [f"{index_word(i, 3)} {index_word(i, 3)} 100/{i:04d}" for i in range(39, -1, -1)])]))
    suite.add("04_structured", "all_same_entry", format_case([("0608", [
        encode_entry(mix_case("alice", k % 4), mix_case("smith", (k + 1) % 4), "0608", "123456", "0608", (k & 1) != 0, (k & 2) != 0, (k // 4) % 3, (k & 8) != 0)
        for k in range(16)
    ])]))
    suite.add("04_structured", "all_same_person_updates", format_case([("0608", [
        f"Alice Smith 0608/{100 + i:04d}" for i in range(30)
    ] + ["Alice Smith 1000"])]))
    suite.add("04_structured", "same_last_many_first", format_case([("200", [f"{index_word(25 - i, 3)} Same 200/{i:03d}" for i in range(26)])]))
    suite.add("04_structured", "same_first_many_last", format_case([("200", [f"Same {index_word(25 - i, 3)} 200/{i:03d}" for i in range(26)])]))
    suite.add("04_structured", "prefix_names", format_case([("300", [
        "A A 300-001", "A Aa 300-002", "A Aaa 300-003", "Aa A 300-004", "Aaa A 300-005", "Ab A 300-006",
    ])]))
    suite.add("04_structured", "alternating_valid_conflict", format_case([("400", [
        "Alice One 400-100",
        "Alice One 400-999",
        "Bob Two 400-999",
        "Alice One 400-200",
        "Alice One 400-888",
        "Cara Three 400-888",
    ])]))

    suite.add("05_adversarial", "cascade_poison_latest", format_case([("050", [
        f"P{index_word(i, 2)} L{index_word(i, 2)} 050/{1000 + i}" for i in range(20)
    ] + [
        f"P{index_word(i, 2)} L{index_word(i, 2)} 050/{9000 + i // 2}" for i in range(20)
    ])]))
    suite.add("05_adversarial", "two_way_poison_then_update", format_case([("050", [
        "Alice One 050-111",
        "Bob Two 050-111",
        "Alice One 050-222",
        "Bob Two 050-333",
        "Eve Three 050-111",
    ])]))
    suite.add("05_adversarial", "revisit_old_number", format_case([("050", [
        "Alice One 050-111",
        "Alice One 050-222",
        "Alice One 050-111",
    ])]))
    suite.add("05_adversarial", "revisit_old_then_conflict", format_case([("050", [
        "Alice One 050-111",
        "Alice One 050-222",
        "Alice One 050-111",
        "Alice One 050-999",
        "Bob Two 050-999",
    ])]))
    suite.add("05_adversarial", "same_digits_different_split", format_case([("050", [
        "Alice One 123-456789",
        "Bob Two 123456-789",
        "Cara Three 1234-56789",
        "Dan Four 12345-6789",
    ])]))
    suite.add("05_adversarial", "home_area_override_collision", format_case([("077", [
        "Alice One 123456",
        "Bob Two 077/123 456",
        "Cara Three 077 - 123456",
        "Dan Four 078/123456",
    ])]))
    suite.add("05_adversarial", "all_formats_equivalence", format_case([("088", [
        "Alice Smith 088-111",
        "Smith,Alice 088/111",
        "088-111 Alice Smith",
        "088/111 Smith,Alice",
        "Alice Smith 111",
        "111 Smith,Alice",
        "0 8 8 / 1 1 1 sMiTh,aLiCe",
        "ALICE smith 1 1 1",
    ])]))
    suite.add("05_adversarial", "swap_first_last", format_case([("088", [
        "Smith,John 111",
        "John,Smith 111",
        "John Smith 222",
        "Smith John 333",
    ])]))

    suite.random_cases(make_random_block, seeds=32)

    all_fmts = []
    for name_first in (True, False):
        for use_comma in (False, True):
            for sep_mode in (0, 1, 2):
                all_fmts.append(encode_entry("alice", "smith", "0608", "220476", "0608", name_first, use_comma, sep_mode, False))
    suite.add("07_exhaustive", "all_12_formats_same", format_case([("0608", all_fmts)]))

    pairs = [("Aa Bb", "111"), ("Aa Bb", "222"), ("Cc Dd", "111"), ("Cc Dd", "222")]
    ex2 = []
    for p1 in pairs:
        for p2 in pairs:
            ex2.append(("010", [f"{p1[0]} {p1[1]}", f"{p2[0]} {p2[1]}"]))
    suite.add("07_exhaustive", "all_2_entry_patterns", format_case(ex2))

    ex3 = []
    for i in range(4):
        for j in range(4):
            for k in range(4):
                p1, p2, p3 = pairs[i], pairs[j], pairs[k]
                if len(ex3) < 49:
                    ex3.append(("010", [f"{p1[0]} {p1[1]}", f"{p2[0]} {p2[1]}", f"{p3[0]} {p3[1]}"]))
    suite.add("07_exhaustive", "triples_part1", format_case(ex3))

    suite.add("08_max_input", "t49_n999_max_len", max_in_text)
    suite.add("09_max_output", "t49_n999_all_unique", max_out_text)

    suite.add("10_format", "mixed_case_all_caps_lower", format_case([("012", [
        "aLiCe sMiTh 123",
        "BOB jones 456",
        "carol WHITE 789",
        "DAVE,eVE 012/345",
    ])]))
    suite.add("10_format", "extra_blank_lines", (
        "2\n\n"
        "2 012\n\n"
        "Alice Smith 123\n\n"
        "Bob Jones 456\n\n"
        "1 099\n"
        "Cara Lee 789\n\n"
    ))
    suite.add("10_format", "phone_spacing_variants", format_case([("012", [
        "Alice One 0 1 2 / 3 4 5 6",
        "Bob Two 01 2-34 56 7",
        "Cara Three 012  /  9 9 9",
        "Dan Four 1 2 3 4 5",
    ])]))

    state_blocks = []
    for c in range(10):
        state_blocks.append((f"{100 + c:03d}", [
            "Alice Smith 12345",
            "Bob Jones 67890",
            "Alice Smith 67890" if c % 2 == 0 else "Bob Jones 54321",
        ]))
    suite.add("11_state", "repeated_same_names_diff_home", format_case(state_blocks))
    suite.add("11_state", "alternating_empty_full", format_case([
        ("012", ["A B 111", "C D 111"]),
        ("013", ["E F 222"]),
        ("014", ["G H 333", "I J 333", "K L 333"]),
        ("015", ["M N 444", "M N 555"]),
        ("016", ["A B 111", "C D 222"]),
    ]))

    suite.add("12_numeric", "ten_digit_leading_zeros", format_case([("0000000000", [
        "Aa Bb 0000000000/0000000001",
        "Ac Bd 0000000001/0000000000",
        "Ae Bf 9999999999/9999999999",
        "Ag Bh 4294967296/4294967295",
        "Ai Bj 9223372036/8547758070",
        "Ak Bl 0000000000-0000000002",
        "Am Bn 0000000002",
    ])]))

    suite.add("13_long_run", "t49_n999_mixed", make_long_run_case())
    suite.add("14_extreme", "t49_n999_combined_max", make_extreme_case())

    env1 = (
        "2\r\n"
        "  3   0012\t\r\n"
        "  Sastre,Carlos\t030 / 64 736 666  \r\n"
        "030-64736666   SASTRE,carlos\r\n"
        "Alice\tBob   000123\r\n"
        "1\t0999\r\n"
        "  0999 / 111 222\tZoe   Young"
    )
    suite.add("15_envelope", "crlf_tabs_eof", env1, expected=oracle(env1), raw=True)
    env2 = "1\n2 0608\nAlice Smith 0608/12345   \n0608 - 67890 Bob Jones   \n   "
    suite.add("15_envelope", "trailing_spaces_eof", env2, expected=oracle(env2), raw=True)

    suite.skip("16_recursion", "entries are flat independent records per testcase with no recursive or tree structure")
    suite.add("17_memory", "t49_n999_distinct_strings", make_memory_case())
    suite.skip("18_precision", "problem compares normalized alphabetic names and digit strings without floating point arithmetic")
    suite.add("19_collision", "clustered_prefixes_n999", make_collision_case())
    suite.add("20_heuristic_trap", "poison_and_revert_traps", format_case([("012", [
        "Alice Smith 012-100",
        "Alice Smith 012-200",
        "Bob Jones 012-200",
        "Bob Jones 012-300",
        "Cara Lee 012-400",
        "Cara Lee 012-500",
        "Cara Lee 012-400",
        "Dan Wu 012-100",
        "Dan Wu 012-600",
        "Eve Ho 012-700",
        "Eve Ho 012-300",
    ])]))

    report = suite.write()
    print(f"PHONMESS cases={report['case_count']} seeds={report['random_seed_count']} "
          f"in={report['total_input_bytes']} out={report['total_output_bytes']} "
          f"max_in={report['max_input_bytes']} max_out={report['max_output_bytes']}")


if __name__ == "__main__":
    main()
