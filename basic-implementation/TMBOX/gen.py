#!/usr/bin/env python3
from pathlib import Path
import random
import re
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

NOTES = ("da", "di", "um")
ALPHABET = ("da", "di", "um", "sh")
ALL_SYMS = tuple(first + second for first in ALPHABET for second in ALPHABET)
ALL_SYM_SET = set(ALL_SYMS)
SOUND_SYMS = tuple(first + second for first in NOTES for second in NOTES)
SOUND_SYM_SET = set(SOUND_SYMS)
DELTA = {"da": 1, "di": -1, "um": 0}
RULE_RE = re.compile(r"^\d{1,3} (?:da|di|um|sh){2} \d{1,3} (?:da|di|um|sh){2} (?:da|di|um)$")
STEP_LIMIT = 20000
MAX_CELLS = 500
MAX_INPUT_BYTES = 12500

SAMPLE_INPUT = (
    "da da|da da|da da|di di|um um\n"
    "um da|um da|um da|da um|di di\n"
)

EXAMPLE_RULES = (
    "000 dada 000 dada da\n"
    "000 umda 000 dada da\n"
    "000 shsh 000 shsh da\n"
    "000 didi 001 didi di\n"
    "001 dada 002 didi di\n"
)


def parse_rules(text):
    rules = {}
    for line_no, raw_line in enumerate(text.splitlines(), 1):
        line = raw_line.strip()
        if not line:
            continue
        if not RULE_RE.match(line):
            raise ValueError(f"invalid rule format at line {line_no}: {line!r}")
        s1_txt, c1, s2_txt, c2, move = line.split(" ")
        s1 = int(s1_txt)
        s2 = int(s2_txt)
        if not (0 <= s1 <= 999 and 0 <= s2 <= 999):
            raise ValueError(f"state out of range 0..999 at line {line_no}: {line!r}")
        if c1 not in ALL_SYM_SET or c2 not in ALL_SYM_SET:
            raise ValueError(f"invalid symbol at line {line_no}: {line!r}")
        if move not in DELTA:
            raise ValueError(f"invalid move at line {line_no}: {line!r}")
        key = (s1, c1)
        if key in rules:
            raise ValueError(f"duplicate rule for ({s1:03d}, {c1}) at line {line_no}")
        rules[key] = (s2, c2, move)
    if not rules:
        raise ValueError("empty rule set")
    return rules


def parse_tapes(text):
    tapes = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        cleaned = line.replace("|", " ").replace("\t", " ")
        tokens = [tok for tok in cleaned.split(" ") if tok]
        if tokens == ["EMPTY"]:
            tapes.append([])
            continue
        joined = []
        for tok in tokens:
            if tok in SOUND_SYM_SET:
                joined.append(tok)
            elif tok in NOTES:
                joined.append(tok)
            elif len(tok) % 4 == 0 and all(
                tok[pos:pos + 4] in SOUND_SYM_SET for pos in range(0, len(tok), 4)
            ):
                for pos in range(0, len(tok), 4):
                    joined.append(tok[pos:pos + 4])
            else:
                raise ValueError(f"invalid tape token {tok!r}")
        if all(item in NOTES for item in joined):
            if len(joined) % 2 != 0:
                raise ValueError("odd number of notes in tape")
            cells = [joined[pos] + joined[pos + 1] for pos in range(0, len(joined), 2)]
        else:
            if not all(item in SOUND_SYM_SET for item in joined):
                raise ValueError("mixed note and cell tokens in tape")
            cells = joined
        if len(cells) > MAX_CELLS:
            raise ValueError(f"tape exceeds {MAX_CELLS} cells: {len(cells)}")
        tapes.append(cells)
    return tapes


def edit_distance(seq_a, seq_b):
    start = 0
    end_a = len(seq_a)
    end_b = len(seq_b)
    while start < end_a and start < end_b and seq_a[start] == seq_b[start]:
        start += 1
    while end_a > start and end_b > start and seq_a[end_a - 1] == seq_b[end_b - 1]:
        end_a -= 1
        end_b -= 1
    len_a = end_a - start
    len_b = end_b - start
    if len_a == 0:
        return len_b
    if len_b == 0:
        return len_a
    if len_a < len_b:
        seq_a, seq_b = seq_b, seq_a
        end_a, end_b = end_b, end_a
        len_a, len_b = len_b, len_a
    slice_b = seq_b[start:end_b]
    prev = list(range(len_b + 1))
    for offset_a in range(len_a):
        ch_a = seq_a[start + offset_a]
        cur = [offset_a + 1] + [0] * len_b
        for offset_b in range(len_b):
            cost = prev[offset_b] if ch_a == slice_b[offset_b] else prev[offset_b] + 1
            delete_cost = prev[offset_b + 1] + 1
            insert_cost = cur[offset_b] + 1
            if delete_cost < cost:
                cost = delete_cost
            if insert_cost < cost:
                cost = insert_cost
            cur[offset_b + 1] = cost
        prev = cur
    return prev[len_b]


def simulate_tape(rules, cells):
    tape = {idx: sym for idx, sym in enumerate(cells)}
    state = 0
    head = 0
    played = []
    for _ in range(STEP_LIMIT):
        sym = tape.get(head, "shsh")
        rule = rules.get((state, sym))
        if rule is None:
            return played, True
        next_state, write_sym, move = rule
        if write_sym == "shsh":
            tape.pop(head, None)
        else:
            tape[head] = write_sym
        played.append(move)
        state = next_state
        head += DELTA[move]
    return played, False


def verify_certificate(inp_text, out_text):
    rules = parse_rules(out_text)
    tapes = parse_tapes(inp_text)
    total_score = 0
    total_notes = 0
    perfect = 0
    dist_cache = {}
    for cells in tapes:
        played, halted = simulate_tape(rules, cells)
        if not halted:
            raise ValueError(f"machine failed to halt within {STEP_LIMIT} steps")
        required = []
        for sym in cells:
            required.append(sym[:2])
            required.append(sym[2:])
        cache_key = (tuple(required), tuple(played))
        if cache_key in dist_cache:
            dist = dist_cache[cache_key]
        else:
            dist = edit_distance(played, required)
            dist_cache[cache_key] = dist
        score = max(0, len(required) - dist)
        total_score += score
        total_notes += len(required)
        if dist == 0:
            perfect += 1
    return total_score, total_notes, perfect, len(tapes)


def build_reference_rules():
    cap_tern = 5
    cap_bin = 6
    max_extra = 494
    queue_ids = {}
    queue_order = []

    def ensure_queue(tup):
        if tup not in queue_ids:
            queue_ids[tup] = len(queue_order)
            queue_order.append(tup)
        return queue_ids[tup]

    ensure_queue(())

    def add_ternary(cur):
        if cur:
            ensure_queue(cur)
        if len(cur) == cap_tern:
            return
        for note in NOTES:
            add_ternary(cur + (note,))

    def add_binary(cur):
        if len(cur) > cap_tern:
            ensure_queue(cur)
        if len(cur) == cap_bin:
            return
        for note in ("da", "um"):
            add_binary(cur + (note,))

    add_ternary(())
    add_binary(())
    da_full = ("da",) * cap_bin
    da_full_id = queue_ids[da_full]
    extra_ids = [da_full_id]
    next_id = len(queue_order)
    for _ in range(1, max_extra + 1):
        extra_ids.append(next_id)
        next_id += 1
    assert next_id <= 1000

    def shrink_queue(items):
        buf = list(items)
        while tuple(buf) not in queue_ids:
            if "di" in buf:
                buf.remove("di")
            else:
                buf.pop(0)
        return queue_ids[tuple(buf)]

    lines = []

    def emit(s1, c1, s2, c2, move):
        lines.append(f"{s1:03d} {c1} {s2:03d} {c2} {move}")

    emit(0, "shum", 0, "dash", "um")
    emit(0, "shda", 0, "umsh", "da")
    emit(0, "shdi", 0, "umsh", "da")
    emit(0, "dash", 0, "umsh", "da")
    emit(0, "dish", 0, "dish", "di")
    for sym in SOUND_SYMS:
        first, second = sym[:2], sym[2:]
        if first == "um":
            emit(0, sym, 0, "sh" + second, "um")
        else:
            write_sym = "dish" if sym == "didi" else "umsh"
            emit(0, sym, queue_ids[(second,)], write_sym, "da")

    for sid, cur in enumerate(queue_order):
        if not cur:
            continue
        front = cur[0]
        popped = queue_ids[cur[1:]]
        if front == "um":
            for sym in ALL_SYMS:
                emit(sid, sym, popped, sym, "um")
            continue
        all_di = all(item == "di" for item in cur)
        emit(sid, "shsh", popped, "shsh", front)
        emit(sid, "umsh", popped, "umsh", front)
        if all_di:
            emit(sid, "dish", sid, "dish", "di")
        else:
            emit(sid, "dish", popped, "dish", front)
        for sym in SOUND_SYMS:
            if sid == da_full_id and sym == "dada":
                emit(sid, sym, extra_ids[1], "umsh", "da")
            else:
                write_sym = "dish" if (all_di and sym == "didi") else "umsh"
                target = shrink_queue(cur[1:] + (sym[:2], sym[2:]))
                emit(sid, sym, target, write_sym, "da")

    for extra_val in range(1, max_extra + 1):
        sid = extra_ids[extra_val]
        prev_id = extra_ids[extra_val - 1]
        fwd_id = extra_ids[extra_val + 1] if extra_val < max_extra else sid
        emit(sid, "shsh", prev_id, "shsh", "da")
        emit(sid, "umsh", prev_id, "umsh", "da")
        emit(sid, "dish", prev_id, "dish", "da")
        emit(sid, "dada", fwd_id, "umsh", "da")
        for sym in SOUND_SYMS:
            if sym == "dada":
                continue
            if "da" in (sym[:2], sym[2:]):
                emit(sid, sym, sid, "umsh", "da")
            else:
                emit(sid, sym, prev_id, "umsh", "da")

    return "\n".join(lines) + "\n"


REFERENCE_OUTPUT = build_reference_rules()
MAX_OUTPUT_BYTES = len(REFERENCE_OUTPUT.encode("utf-8"))


def oracle(_inp_text):
    return REFERENCE_OUTPUT


def format_tape(cells):
    return " ".join(cells)


def rand_tape(rng, cell_count, weights=None):
    if weights is None:
        return format_tape([rng.choice(SOUND_SYMS) for _ in range(cell_count)])
    notes = [rng.choices(NOTES, weights=weights)[0] for _ in range(2 * cell_count)]
    return format_tape([notes[idx] + notes[idx + 1] for idx in range(0, len(notes), 2)])


def self_check():
    score, notes, perf, count = verify_certificate(SAMPLE_INPUT, EXAMPLE_RULES)
    assert (score, notes, perf, count) == (8, 20, 0, 2), (score, notes, perf, count)
    assert edit_distance(["da", "da", "da"], ["da", "um", "da"]) == 1
    assert edit_distance([], ["da", "di"]) == 2
    assert edit_distance(["um", "da"], ["um", "da"]) == 0
    ref_score, ref_notes, ref_perf, ref_count = verify_certificate(SAMPLE_INPUT, REFERENCE_OUTPUT)
    assert ref_score >= 18 and ref_notes == 20 and ref_perf >= 1 and ref_count == 2


def build_suite():
    self_check()
    suite = Suite(
        "TMBOX",
        oracle,
        ROOT,
        level=2,
        min_random_seeds=32,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )
    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "empty_tape", "EMPTY\n")
    for sym in ("dada", "didi", "umum", "daum", "umda", "dadi"):
        suite.add("02_tiny", f"one_{sym}", f"{sym}\n")

    suite.add("03_boundary", "all_da_500", format_tape(["dada"] * 500) + "\n")
    suite.add("03_boundary", "all_di_500", format_tape(["didi"] * 500) + "\n")
    suite.add("03_boundary", "all_um_500", format_tape(["umum"] * 500) + "\n")
    suite.add("03_boundary", "all_da_6", format_tape(["dada"] * 6) + "\n")
    suite.add("03_boundary", "all_da_7", format_tape(["dada"] * 7) + "\n")
    suite.add("03_boundary", "all_di_5", format_tape(["didi"] * 5) + "\n")
    suite.add("03_boundary", "all_di_6", format_tape(["didi"] * 6) + "\n")

    suite.add("04_structured", "alt_dadi", format_tape(["dadi"] * 120) + "\n")
    suite.add("04_structured", "alt_daum", format_tape(["daum"] * 120) + "\n")
    suite.add("04_structured", "alt_dium", format_tape(["dium"] * 120) + "\n")
    suite.add("04_structured", "blocks", format_tape(["dada"] * 40 + ["didi"] * 40 + ["umum"] * 40 + ["dada"] * 40) + "\n")
    suite.add("04_structured", "all_nine_repeat", format_tape(list(SOUND_SYMS) * 20) + "\n")

    suite.add("05_adversarial", "di_prefix_then_da", format_tape(["didi"] * 30 + ["dada"] * 30) + "\n")
    suite.add("05_adversarial", "da_prefix_then_di", format_tape(["dada"] * 30 + ["didi"] * 30) + "\n")
    suite.add("05_adversarial", "da_full_drain_um", format_tape(["dada"] * 20 + ["umum"] * 20 + ["didi"] * 20) + "\n")
    suite.add("05_adversarial", "di_then_da_then_di", format_tape(["didi", "dada"] * 40) + "\n")

    def make_random_block(rng, per_seed):
        lines = []
        remaining = per_seed
        while remaining > 0:
            size = min(remaining, rng.randint(1, 25))
            choice = rng.randint(0, 4)
            if choice == 0:
                lines.append(rand_tape(rng, size))
            elif choice == 1:
                lines.append(rand_tape(rng, size, (0.7, 0.15, 0.15)))
            elif choice == 2:
                lines.append(rand_tape(rng, size, (0.15, 0.7, 0.15)))
            elif choice == 3:
                lines.append(rand_tape(rng, size, (0.15, 0.15, 0.7)))
            else:
                lines.append(rand_tape(rng, size, (0.5, 0.0, 0.5)))
            remaining -= size
        return "\n".join(lines) + "\n"

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        items = []
        for idx, sym_a in enumerate(SOUND_SYMS):
            items.append((f"pair_{idx:02d}_{sym_a}", f"{sym_a} {SOUND_SYMS[(idx + 1) % 9]}\n"))
        return items

    suite.exhaustive_cases(make_exhaustive)

    max_rng = random.Random(9001)
    suite.add(
        "08_max_input",
        "five_500_cell_tapes",
        "\n".join([
            format_tape(["dada"] * 500),
            format_tape(["didi"] * 500),
            format_tape(["umum"] * 500),
            rand_tape(max_rng, 500),
            rand_tape(max_rng, 500, (0.75, 0.15, 0.10)),
        ]) + "\n",
    )

    suite.add("09_max_output", "full_rule_table", format_tape(["daum"] * 50 + ["dadi"] * 50) + "\n")

    suite.add("10_format", "pipe_separated", "da da|um da|di um|um um|da di\n\nda di|da um\n")
    suite.add("10_format", "leading_trailing_spaces", "  dada   umum  didi  \n\n  daum  \n")

    suite.add("11_state", "repeated_mixed", "\n".join([
        format_tape(["dada"] * 10),
        format_tape(["didi"] * 10),
        format_tape(["umum"] * 10),
        format_tape(["dada"] * 10),
    ]) + "\n")

    suite.add("12_numeric", "da_counter_cap", format_tape(["dada"] * 499) + "\n" + format_tape(["dada"] * 500) + "\n")
    suite.add("12_numeric", "boundary_lengths", "\n".join(format_tape(["dada"] * k) for k in (1, 5, 6, 7, 100, 494)) + "\n")

    long_rng = random.Random(777)
    suite.add(
        "13_long_run",
        "many_heavy_tapes",
        "\n".join(
            [rand_tape(long_rng, 250) for _ in range(4)]
            + [format_tape(["dada"] * 500), format_tape(["didi"] * 500)]
        ) + "\n",
    )

    ext_rng = random.Random(888)
    suite.add(
        "14_extreme",
        "combined_max_500",
        "\n".join([
            format_tape(["dada"] * 500),
            format_tape(["didi"] * 500),
            format_tape(["umum"] * 500),
            rand_tape(ext_rng, 500, (0.5, 0.0, 0.5)),
            rand_tape(ext_rng, 500),
        ]) + "\n",
    )

    suite.add("15_envelope", "crlf_and_tabs_no_eof", "dada\tumum\tdidi\r\n\r\numda\tdaum", raw=True, expected=REFERENCE_OUTPUT)
    suite.add("15_envelope", "concatenated_cells", "dadadididaumumdiumum\n", raw=True, expected=REFERENCE_OUTPUT)

    suite.skip("16_recursion", "TMBOX uses a flat state-symbol transition table with no recursive input or graph structure.")
    suite.add("17_memory", "full_500_all_symbols", format_tape([SOUND_SYMS[i % 9] for i in range(500)]) + "\n")
    suite.skip("18_precision", "TMBOX uses discrete integer states, 16 tape symbols, and unit-cost edit distance with no floating point.")
    suite.skip("19_collision", "TMBOX uses a fixed alphabet of 16 two-note symbols and states 0..999 with no hash-key input.")
    suite.add(
        "20_heuristic_trap",
        "beats_naive_cell_plus1",
        "\n".join([
            format_tape(["dada"] * 200),
            format_tape(["didi"] * 200),
            format_tape(["daum"] * 100),
            format_tape(["umda"] * 100),
        ]) + "\n",
    )

    report = suite.write()
    print(f"wrote {report['case_count']} cases, {report['total_input_bytes']} in B, {report['total_output_bytes']} out B")


def main():
    if len(sys.argv) == 5 and sys.argv[1] == "--compare":
        inp_text = Path(sys.argv[2]).read_text(encoding="utf-8")
        exp_text = Path(sys.argv[3]).read_text(encoding="utf-8")
        got_text = Path(sys.argv[4]).read_text(encoding="utf-8")
        got_score, got_notes, got_perf, got_cnt = verify_certificate(inp_text, got_text)
        exp_score, exp_notes, exp_perf, exp_cnt = verify_certificate(inp_text, exp_text)
        if got_notes != exp_notes or got_cnt != exp_cnt:
            print(f"MISMATCH notes={got_notes}/{exp_notes} tapes={got_cnt}/{exp_cnt}")
            raise SystemExit(1)
        if got_score < exp_score:
            print(f"WORSE score={got_score}/{got_notes} < expected={exp_score}/{exp_notes}")
            raise SystemExit(1)
        print(f"score={got_score}/{got_notes} perf={got_perf}/{got_cnt} exp={exp_score}")
        return
    build_suite()


if __name__ == "__main__":
    main()
