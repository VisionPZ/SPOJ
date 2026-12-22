#!/usr/bin/env python3
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOOLS = ROOT
while TOOLS != TOOLS.parent and not (TOOLS / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    TOOLS = TOOLS.parent
sys.path.insert(0, str(TOOLS / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

VALID = frozenset("<>+-.[]")
TAPE_SIZE = 32768
MAX_CMDS = 128000
MAX_STEPS = 40_000_000


def parse_bf(raw_bytes):
    cmds = bytearray()
    in_comment = False
    for b in raw_bytes:
        if in_comment:
            if b == 10:
                in_comment = False
            continue
        if b == 37:
            in_comment = True
            continue
        ch = chr(b)
        if ch in VALID:
            cmds.append(b)
    stack = []
    jump = {}
    for idx, b in enumerate(cmds):
        if b == 91:
            stack.append(idx)
        elif b == 93:
            if not stack:
                return None, None
            match = stack.pop()
            jump[match] = idx
            jump[idx] = match
    if stack:
        return None, None
    return bytes(cmds), jump


def oracle(text):
    raw = text.encode("latin-1")
    cmds, jump = parse_bf(raw)
    if cmds is None:
        return "COMPILE ERROR\n"
    tape = bytearray(TAPE_SIZE)
    ptr = 0
    pc = 0
    out = bytearray()
    steps = 0
    n = len(cmds)
    while pc < n:
        steps += 1
        if steps > MAX_STEPS:
            raise RuntimeError(f"oracle exceeded {MAX_STEPS} steps")
        op = cmds[pc]
        if op == 62:
            ptr = (ptr + 1) & 32767
        elif op == 60:
            ptr = (ptr - 1) & 32767
        elif op == 43:
            tape[ptr] = (tape[ptr] + 1) & 255
        elif op == 45:
            tape[ptr] = (tape[ptr] - 1) & 255
        elif op == 46:
            v = tape[ptr]
            assert v < 128, f"non-ASCII output byte {v} cannot be stored in UTF-8 manifest"
            out.append(v)
        elif op == 91:
            if tape[ptr] == 0:
                pc = jump[pc]
        elif op == 93:
            if tape[ptr] != 0:
                pc = jump[pc]
        pc += 1
    return out.decode("ascii")


def make_print_bytes(vals):
    parts = []
    cur = 0
    for v in vals:
        assert 0 <= v < 128
        diff = v - cur
        if diff > 0:
            parts.append("+" * diff)
        elif diff < 0:
            parts.append("-" * (-diff))
        parts.append(".")
        cur = v
    return "".join(parts)


def make_repeat_fast(ch_code, count):
    parts = [">" + "+" * ch_code + "<"]
    rem = count
    while rem > 0:
        chunk = min(rem, 250 * 250)
        if chunk >= 250:
            a = chunk // 250
            parts.append("[-]" + "+" * a + "[>>" + "+" * 250 + "[<.>-]<<-]")
            rem -= a * 250
        else:
            parts.append("[-]" + "+" * chunk + "[>.<-]")
            rem -= chunk
    return "".join(parts)


def make_random_program(rng, idx):
    if idx % 8 == 7:
        base = "".join(rng.choice("+-><.[], a%x\n") for _ in range(rng.randint(10, 60)))
        bad = rng.choice(["[", "]", "][", "[[]", "[]]"])
        pos = rng.randint(0, len(base))
        return base[:pos] + bad + base[pos:] + "\n"
    chunks = []
    n_blocks = rng.randint(5, 25)
    for _ in range(n_blocks):
        kind = rng.randint(0, 6)
        if kind == 0:
            chunks.append(rng.choice(["+", "-"]) * rng.randint(1, 15))
        elif kind == 1:
            chunks.append(rng.choice([">", "<"]) * rng.randint(1, 10))
        elif kind == 2:
            val = rng.randint(0, 127)
            chunks.append("[-]" + "+" * val + ".")
        elif kind == 3:
            a = rng.randint(1, 12)
            b = rng.randint(1, 10)
            chunks.append("[-]" + "+" * a + "[>" + "+" * b + "<-]>" + "[-]")
        elif kind == 4:
            chunks.append("[-][" + rng.choice(["+", "-", ">", "<", ".", "[]"]) * rng.randint(1, 8) + "]")
        elif kind == 5:
            noise = rng.choice(["% [ unclosed\n", "% ] extra\n", "% a % b\n", ",XYZ,\t"])
            chunks.append(noise)
        else:
            chunks.append("[-]" + "+" * rng.randint(1, 5) + "[>[-]+<-]>[-]")
    if rng.random() < 0.7:
        chunks.append("[-]" + "+" * rng.randint(32, 126) + ".")
    return "".join(chunks) + "\n"


def check_oracle_basics():
    sample1 = (
        "++++++++[>+++++++++ % hello-world.\n"
        "<-]>.<+++++[>++++++<-]>-.+++++++..\n"
        "+++.<++++++++[>>++++<<-]>>.<<++++[>\n"
        "------<-]>.<++++[>++++++<-]>.+++.\n"
        "------.--------.>+.\n"
    )
    assert oracle(sample1) == "Hello World!"
    assert oracle("[]]\n") == "COMPILE ERROR\n"
    assert oracle("") == ""
    assert oracle("% [ + ]\n+") == ""
    assert oracle("][") == "COMPILE ERROR\n"
    assert oracle("+.++]") == "COMPILE ERROR\n"
    assert oracle("+.+[.") == "COMPILE ERROR\n"
    cmds, _ = parse_bf(b"Urban M\xfcller % \xff[]\n+.")
    assert cmds == b"+."


def build():
    check_oracle_basics()
    suite = Suite(
        "BRAINF_K",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=MAX_CMDS,
        max_output_bytes=MAX_CMDS,
    )

    sample1 = (
        "++++++++[>+++++++++ % hello-world.\n"
        "<-]>.<+++++[>++++++<-]>-.+++++++..\n"
        "+++.<++++++++[>>++++<<-]>>.<<++++[>\n"
        "------<-]>.<++++[>++++++<-]>.+++.\n"
        "------.--------.>+.\n"
    )
    suite.add("01_sample", "hello", sample1, raw=True)
    suite.add("01_sample", "error", "[]]\n", raw=True)

    suite.add("02_tiny", "empty", "", raw=True)
    suite.add("02_tiny", "dot_zero", ".", raw=True)
    suite.add("02_tiny", "single_plus", "+", raw=True)
    suite.add("02_tiny", "single_minus", "-", raw=True)
    suite.add("02_tiny", "single_gt", ">", raw=True)
    suite.add("02_tiny", "single_lt", "<", raw=True)
    suite.add("02_tiny", "single_open", "[", raw=True)
    suite.add("02_tiny", "single_close", "]", raw=True)
    suite.add("02_tiny", "empty_loop", "[]", raw=True)
    suite.add("02_tiny", "comment_only", "% hello []", raw=True)
    suite.add("02_tiny", "whitespace", "   \n\t\r\n  ", raw=True)

    suite.add("03_boundary", "byte_wrap_up", "+" * 256 + ".", raw=True)
    suite.add("03_boundary", "byte_wrap_down_zero", "-" * 256 + ".", raw=True)
    suite.add("03_boundary", "byte_wrap_down_ascii", "-" * 191 + ".", raw=True)
    suite.add("03_boundary", "byte_wrap_127", "-" * 129 + ".", raw=True)
    suite.add("03_boundary", "ptr_wrap_left", "<" + "+" * 65 + ".>+" + "." + "<" * 32768 + ".", raw=True)
    suite.add("03_boundary", "ptr_wrap_right", "+" * 66 + ">" * 32768 + ".", raw=True)
    suite.add("03_boundary", "ptr_wrap_both", "<" * 5 + "+" * 67 + ">" * 5 + "+" * 68 + "." + "<" * 5 + ".", raw=True)
    suite.add("03_boundary", "err_after_balanced", "[][]]", raw=True)
    suite.add("03_boundary", "err_open_end", "[][][", raw=True)
    suite.add("03_boundary", "err_close_before_open", "][", raw=True)
    suite.add("03_boundary", "err_dot_before_close", "+" * 65 + ".+]", raw=True)
    suite.add("03_boundary", "err_dot_before_open", "+" * 65 + ".+[", raw=True)
    suite.add("03_boundary", "brackets_in_comment", "% [\n[]\n% ]\n" + "+" * 65 + ".", raw=True)

    suite.add("04_structured", "alternating_pm", "+-" * 100 + "+" * 65 + ".", raw=True)
    suite.add("04_structured", "alternating_lr", "><" * 100 + "+" * 66 + ".", raw=True)
    suite.add("04_structured", "ascii_asc", make_print_bytes(range(128)), raw=True)
    suite.add("04_structured", "ascii_desc", "[-]" + "+" * 127 + (".-" * 127) + ".", raw=True)
    suite.add("04_structured", "nested_empty_loops", "[[][][]]" + "+" * 67 + ".", raw=True)
    suite.add("04_structured", "mul_copy", "+" * 8 + "[>+++++++++<-]>[->+>+<<]>>[-<<+>>]<<.>.", raw=True)

    suite.add("05_adversarial", "skip_comment_brackets", "[% ]\n[\n% [\n]]" + "+" * 65 + ".", raw=True)
    suite.add("05_adversarial", "deep_skip_with_noise", "[[[abc,%][]\n" * 20 + "+" + "]]]" * 20 + "+" * 66 + ".", raw=True)
    suite.add("05_adversarial", "tight_nested_200", "+" * 200 + "[>" + "+" * 200 + "[>" + "+" * 50 + "[-]<-]<-]>>" + "+" * 65 + ".", raw=True)
    suite.add("05_adversarial", "comment_inside_loop", "+++[>+++++ % inner []\n<-]>+" + "+" * 50 + ".", raw=True)
    suite.add("05_adversarial", "multi_percent", "% a % [ % ] % +\n" + "+" * 68 + ".", raw=True)
    suite.add("05_adversarial", "omitted_comma", ",+,+,,+," * 16 + ",,+,.,", raw=True)
    suite.add("05_adversarial", "unicode_comment", "Urban M\u00fcller % \u00e9\u00e0[]\n" + "+" * 69 + ".", raw=True)
    suite.add("05_adversarial", "late_close_error", "[]" * 1000 + "]", raw=True)
    suite.add("05_adversarial", "late_open_error", "[]" * 1000 + "[", raw=True)

    for seed in range(32):
        rng = random.Random(20260000 + seed * 7919)
        prog = make_random_program(rng, seed)
        suite.add("06_random", f"s{seed:02d}", prog, seed=seed, raw=True)

    ex_idx = 0
    for length in (1, 2, 3):
        alphabet = "+.[]"
        total = len(alphabet) ** length
        for mask in range(total):
            x = mask
            chars = []
            for _ in range(length):
                chars.append(alphabet[x % len(alphabet)])
                x //= len(alphabet)
            prog = "".join(chars)
            if prog in ("", "+", ".", "[", "]", "[]", "]["):
                continue
            if "[" in prog and "]" in prog and prog.index("[") < prog.index("]"):
                before = prog[:prog.index("[")]
                if "+" in before:
                    continue
            suite.add("07_exhaustive", f"e{ex_idx:03d}", prog, raw=True)
            ex_idx += 1

    max_cmds_prog = ("+-" * 31999) + "+" * 65 + ".[-]" + ("[]" * 15965) + "+"
    assert len(max_cmds_prog) <= MAX_CMDS
    pad_len = MAX_CMDS - len(max_cmds_prog)
    max_cmds_prog = max_cmds_prog + ("+-" * (pad_len // 2)) + ("+" if pad_len % 2 else "")
    assert len(max_cmds_prog) == MAX_CMDS
    suite.add("08_max_input", "cmds_128k", max_cmds_prog, raw=True)

    noisy_max = ("% comment []\n" + "+-" * 3000 + "\n") * 20 + "+" * 66 + "."
    suite.add("08_max_input", "cmds_with_comments", noisy_max, raw=True)

    out_128k = make_repeat_fast(65, MAX_CMDS)
    assert len(oracle(out_128k)) == MAX_CMDS
    suite.add("09_max_output", "out_128k_A", out_128k, raw=True)

    out_128k_alt = (
        ">" + "+" * 65 + ">" + "+" * 66 + ">" + "+" * 10 + "<<<"
        + "+" * 200 + "[>>>>" + "+" * 213 + "[<<<.>.>.>-]<<<<-]"
        + "+" * 200 + "[>.<-]"
    )
    alt_expected = oracle(out_128k_alt)
    assert len(alt_expected) == 128000
    suite.add("09_max_output", "out_128k_alt", out_128k_alt, raw=True)

    suite.add("10_format", "mixed_layout", "\n\n  \t  +++ \t\n\n  % ignore []\n  " + "+" * 62 + " .\n\n", raw=True)
    suite.add("10_format", "alpha_noise", "HelloWorld,123!@#" + "+" * 67 + "xyz.", raw=True)

    tape_state = (
        "+" * 65 + ">" * 1 + "+" * 66 + ">" * 999 + "+" * 67
        + ">" * 15384 + "+" * 68 + ">" * 16382 + "+" * 69 + ">" + "+" * 70
        + "." + "<" + "." + "<" * 16382 + "." + "<" * 15384 + "." + "<" * 999 + "." + "<" + "."
    )
    suite.add("11_state", "distant_cells", tape_state, raw=True)

    num_prog = (
        "-" + "+" + "+" * 65 + "."
        + "[-]" + "-" * 129 + "."
        + "[-]" + "+" * 255 + "[>-<-]>++."
    )
    suite.add("12_numeric", "wrap_255_and_loops", num_prog, raw=True)

    long_run = (
        ("[-]" + "+" * 10 + "[>++++++<-]>[-]" + "<") * 400
        + "+" * 255 + "[>" + "+" * 255 + "[>+-<-]<-]>>" + "+" * 72 + "."
    )
    suite.add("13_long_run", "seq_and_nested_loops", long_run, raw=True)

    ext_prefix = (
        "Urban M\u00fcller % [unclosed]\r\n"
        + "<" + "+" * 65 + ">"
        + "[-]" + "+" * 255 + "[>" + "+" * 255 + "[>" + "+" * 1 + "<-]<-]>>[-]"
        + make_repeat_fast(66, MAX_CMDS)
    )
    rem_ext = MAX_CMDS - len(parse_bf(ext_prefix.encode("latin-1"))[0])
    assert rem_ext >= 0
    ext_prog = ext_prefix + "[]" * (rem_ext // 2) + ("% [pad]\n" if rem_ext % 2 == 0 else ",+-\n")
    ext_cmds, ext_j = parse_bf(ext_prog.encode("latin-1"))
    assert ext_cmds is not None and len(ext_cmds) <= MAX_CMDS
    suite.add("14_extreme", "combined_maxima", ext_prog, raw=True)

    suite.add("15_envelope", "crlf_comments", "% [\r\n" + "+" * 65 + ".\r\n% ]\r\n", raw=True)
    suite.add("15_envelope", "eof_no_newline", "+" * 68 + ".% [", raw=True)
    suite.add("15_envelope", "tabs_trailing_spaces", "\t+++\t \n\t" + "+" * 62 + ".\t \n", raw=True)
    suite.add("15_envelope", "nul_bytes_input", "\x00+\x00.-\x00[\x00]\x00+\x00.", raw=True)
    suite.add("15_envelope", "nul_in_comment", "% \x00 [\r\n+\x00.", raw=True)
    suite.add("15_envelope", "ctrl_bytes_out", make_print_bytes([0, 9, 10, 13, 32, 126, 127]), raw=True)

    deep_rec = "[" * 63999 + "+" + "]" * 63999 + "+" * 65 + "."
    suite.add("16_recursion", "depth_63999", deep_rec, raw=True)

    mem_prog = "+".join([">"] * 32768) + ">>" + "+" * 65 + ".<" + "+" * 66 + "."
    assert len(mem_prog) <= MAX_CMDS
    suite.add("17_memory", "touch_all_32768_cells", mem_prog, raw=True)

    suite.skip(
        "18_precision",
        "All brainf*ck operations use exact byte arithmetic modulo 256 and integer pointer arithmetic modulo 32768 with no floating-point values.",
    )
    suite.skip(
        "19_collision",
        "The language uses a fixed 32768-byte array indexed directly by the byte pointer with no hash table or keys.",
    )
    suite.skip(
        "20_heuristic_trap",
        "This problem specifies an exact deterministic interpreter for brainf*ck commands with no optimization objective or greedy choice.",
    )

    suite.write()


if __name__ == "__main__":
    build()
