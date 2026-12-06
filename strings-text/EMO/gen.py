#!/usr/bin/env python3
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

NBSP = "\u00a0"


def is_emoji(word):
    return 2 <= len(word) <= 5 and word[0] in ":->"


def correct_line(raw):
    parts = re.split(r"([ \u00a0]+)", raw)
    words = [(parts[index], parts[index - 1] if index else "")
             for index in range(0, len(parts), 2) if parts[index]]
    kept = []
    pending = False
    for word, separator in words:
        emoji = is_emoji(word)
        if emoji and pending:
            pending = False
            continue
        pending = emoji
        kept.append((word.replace("\u201c", '"').replace("\u201d", '"'), separator))
    if not kept:
        return ""
    pieces = []
    if kept[0][1] and is_emoji(words[0][0]):
        pieces.append(NBSP if NBSP in kept[0][1] else " ")
    pieces.append(kept[0][0])
    for word, separator in kept[1:]:
        pieces.append(" ")
        pieces.append(word)
    return "".join(pieces)


def oracle(text):
    corrected_lines = []
    for line in text.split("\n"):
        line = line.rstrip("\r")
        stripped = line.lstrip(" \u00a0")
        if not stripped:
            continue
        if stripped.startswith("#"):
            break
        marker = stripped.find("#")
        stop = marker != -1
        if stop:
            stripped = stripped[:marker]
        leading = line[:len(line) - len(line.lstrip(" \u00a0"))]
        corrected_lines.append(correct_line(leading + stripped))
        if stop:
            break
    return "\n".join(corrected_lines) + ("\n" if corrected_lines else "")


SAMPLE_INPUT = (
    "Always remember: \u201cFor every problem there is a fast, easy and wrong solution\u201d :P :[ .\n"
    " Sometimes a line :O :T may contain only emoticons like the next  one.\n"
    "\u00a0-_- -__ .\n"
    " And can be of different lengths too -_- -_ .Even if both emoticons in a pair are correct, only one remains, Consider this case: :/ :) .\n"
    "#\n"
)
SAMPLE_OUTPUT = (
    'Always remember: "For every problem there is a fast, easy and wrong solution" :P .\n'
    "Sometimes a line :O may contain only emoticons like the next one.\n"
    "\u00a0-_- .\n"
    "And can be of different lengths too -_- .Even if both emoticons in a pair are correct, only one remains, Consider this case: :/ .\n"
)

EMOJIS = [":P", ":)", ":D", ":[", ":/", ":O", ":T", ":-P",
          ":>", "-_-", "-__", "-_", ":->", ">:D"]
WORDS = ["Hello", "world", "the", "quick", "brown", "fox", "jumps",
         "over", "lazy", "dog", "Always", "remember", "line", "Consider",
         "this", "case:", "next", "one.", "sentence", "with", "emoticons"]


def make_line(rng):
    entries = [(rng.choice(WORDS), " " * rng.randint(1, 3))
               for _ in range(rng.randint(1, 3))]
    for _ in range(rng.randint(1, 3)):
        first_emoji = rng.choice(EMOJIS)
        second_emoji = rng.choice(EMOJIS)
        first_separator = (NBSP if rng.random() < 0.1
                           else " " * rng.randint(1, 3))
        entries.append((first_emoji, first_separator))
        entries.append((second_emoji, " " * rng.randint(1, 3)))
        entries.append((rng.choice(WORDS), " " * rng.randint(1, 3)))
    text = "".join(separator + word for word, separator in entries)
    return " " * rng.randint(0, 2) + text.lstrip(" ") + " ."


def make_leading_emoji_line(rng):
    first = rng.choice(EMOJIS)
    second = rng.choice(EMOJIS)
    return (rng.choice([" ", "  ", NBSP]) + first +
            rng.choice([" ", "   ", NBSP]) + second + " .")


def document(lines, terminate=True):
    text = "\n".join(lines)
    if terminate:
        text += "\n#\n"
    return text


def random_block(rng, count):
    lines = [make_line(rng) for _ in range(count)]
    lines += [make_leading_emoji_line(rng) for _ in range(max(1, count // 4))]
    return document(lines)


def exhaustive_blocks():
    pairs = [(first, second) for first in EMOJIS for second in EMOJIS]
    for start in range(0, len(pairs), 20):
        lines = [first + " " + second + " ." for first, second in pairs[start:start + 20]]
        yield f"p{start:03d}", document(lines)
    for word in WORDS[:12]:
        yield f"w{word.replace(' ', '_')}", document([word + " :P :[ .", word + " :P ."])


assert oracle(SAMPLE_INPUT) == SAMPLE_OUTPUT
assert oracle("\u00a0-_- -__ .\n#\n") == "\u00a0-_- .\n"
assert oracle(" Hello :P :[ .\n#\n") == "Hello :P .\n"
assert oracle("Only :P :[ :D :-D .\n#\n") == "Only :P :D .\n"
assert oracle("#\n") == ""

suite = Suite("EMO", oracle, ROOT, level=2, max_input_bytes=1000000, max_output_bytes=1000000)
suite.sample(SAMPLE_INPUT)
suite.add_many("02_tiny", [
    "#\n",
    ":P :[ .\n#\n",
    "\u00a0-_- -__ .\n#\n",
    "a .\n#\n",
    " .\n#\n",
    "Hello .\n#\n",
])
suite.add_many("03_boundary", [
    document([":P :[ :D ."]),
    document([":" + "P" * 4 + " :[ ."]),
    document([":P :[ :D :-D :/ :) ."]),
    document(["\u00a0:P :[ ."]),
    document(["a" * 100000 + " :P :[ ."]),
    document(["a" * 900000]),
])
structured_lines = [
    ":P :[ .",
    ":P :P .",
    "-_- -__ .",
    "\u201cHello\u201d :P :[ .",
    "\u00a0-_- -__ .",
    "word :P :[ word :D :) .",
]
suite.add_many("04_structured", [
    document(structured_lines),
    document(structured_lines * 20),
    document([":P " * 100 + "."]),
    document(["-_- " * 100 + "."]),
])
suite.add("05_adversarial", "pairs", document([":P :[ ."] * 20000))
suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_blocks)
max_lines = []
total = 0
rng = random.Random(400)
while total < 980000:
    line = make_line(rng)
    max_lines.append(line)
    total += len(line.encode("utf-8")) + 1
suite.add("08_max_input", "chars", document(max_lines))
output_lines = ["word " * 40 + "." for _ in range(4500)]
suite.add("09_max_output", "chars", document(output_lines))
suite.add_many("10_format", [
    SAMPLE_INPUT.replace("\n", "\r\n"),
    document(structured_lines).replace("\n", "\r\n"),
    document([":P :[ .#"]),
])
suite.add_many("11_state", [
    document([":P :[ ."] * 500),
    document(([":P :[ .", "word ."] * 250)),
    document([":P :[ :D :-D :/ :) ."] * 300),
])
suite.add_many("12_numeric", [
    document(["a" * 900000 + " :P :[ ."]),
    document([":P " * 200000 + "."]),
    document(["x " * 200000 + "."]),
])
suite.add_many("13_long_run", [
    document([":P :[ ."] * 100000),
    document(["word :P :[ :D :-D :/ :) ."] * 30000),
])
suite.add("14_extreme", "combined", document(["\u00a0\u201cHello\u201d :P :[ :D :-D ."] * 30000))
suite.add("15_envelope", "no_nl", SAMPLE_INPUT.rstrip("\n"), raw=True)
suite.add("15_envelope", "no_hash_eof", "Hello :P :[ .", raw=True)
suite.add("15_envelope", "crlf_blanks_hash", "\r\n  Hello   :P   :[   .  \r\n\r\n   \r\n\u00a0-_- -__ .#ignored\r\n", raw=True)
suite.skip("16_recursion", "iterative single-pass line and word scanner uses no recursion")
suite.add("17_memory", "single_token_950k", document(["a" * 950000 + " :P :[ ."]))
suite.skip("18_precision", "all inputs and outputs are character streams with no floating-point numbers")
suite.skip("19_collision", "emoticon detection checks prefix character and length without hash tables")
suite.add_many("20_heuristic_trap", [
    document([":P :P :P .", ":-P :[ :-> .", "Hello :P :[ :D ."]),
    document([":P :P :P :P :P .", "\u00a0:P :[ :D .", " :P :[ :D ."]),
])

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
