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

WORDS = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight',
         'nine', 'ten', 'eleven', 'twelve', 'thirteen', 'fourteen', 'fifteen',
         'sixteen', 'seventeen', 'eighteen', 'nineteen']
TENS = {20: 'twenty', 30: 'thirty', 40: 'forty', 50: 'fifty', 60: 'sixty',
        70: 'seventy', 80: 'eighty', 90: 'ninety'}
VALUE = {word: index for index, word in enumerate(WORDS)}
VALUE.update({word: number for number, word in TENS.items()})
VALUE['fourty'] = 40
TOKEN_PATTERN = re.compile(r'"[^"]*"|\'[^\']*\'|[A-Za-z]+|\.')


def number_word(value):
    if value < 20:
        return WORDS[value]
    tens = value // 10 * 10
    units = value % 10
    return TENS[tens] + (' ' + WORDS[units] if units else '')


def fragment(factor, kind, obj):
    if kind == 'n':
        text = ' '.join(str(obj) for _ in range(factor))
        designator = (number_word(factor) + ' numbers') if factor > 1 else 'number'
        description = designator + ' ' + number_word(obj)
    elif kind == 's':
        text = obj * factor
        quote = '"' if "'" in obj else "'"
        designator = (number_word(factor) + ' strings') if factor > 1 else 'string'
        description = designator + ' ' + quote + obj + quote
    else:
        text = ' ' * factor
        description = (number_word(factor) + ' spaces') if factor > 1 else 'space'
    return description, text, kind


def needs_space(previous_kind, current_kind):
    return ((previous_kind == 'n' and current_kind in ('n', 's')) or
            (previous_kind == 's' and current_kind == 'n'))


def sentence_for(count, fragments, first, empty):
    if empty:
        verb = 'is' if count == 1 else 'are'
        head = 'The first line' if first else (
            'The next line' if count == 1 else 'The next ' + number_word(count) + ' lines')
        return head + ' ' + verb + ' empty.'
    pieces = [fragment(*item) for item in fragments]
    body = ''
    for index, piece in enumerate(pieces):
        if index > 0 and needs_space(pieces[index - 1][2], piece[2]):
            body += ' '
        body += piece[1]
    designators = ' followed by '.join(piece[0] for piece in pieces)
    head = 'The first line' if first else (
        'The next line' if count == 1 else 'The next ' + number_word(count) + ' lines')
    verb = 'contains' if count == 1 else 'contain'
    return head + ' ' + verb + ' ' + designators + '.'


def build_case(groups):
    sentences = []
    expected_lines = []
    first = True
    for count, fragments in groups:
        if fragments is None:
            sentences.append(sentence_for(count, None, first, True))
            expected_lines.extend([''] * count)
        else:
            sentence = sentence_for(count, fragments, first, False)
            body = ''
            pieces = [fragment(*item) for item in fragments]
            for index, piece in enumerate(pieces):
                if index > 0 and needs_space(pieces[index - 1][2], piece[2]):
                    body += ' '
                body += piece[1]
            sentences.append(sentence)
            expected_lines.extend([body] * count)
        first = False
    return sentences, '\n'.join(expected_lines) + '\n'


def decode(text):
    tokens = TOKEN_PATTERN.findall(text)
    sentences = []
    current = []
    for token in tokens:
        if token == '.':
            sentences.append(current)
            current = []
        elif token.startswith(('"', "'")):
            current.append(('s', token[1:-1].replace('\r', '').replace('\n', ' ')))
        else:
            current.append(('w', token.lower()))
    if current:
        sentences.append(current)

    def read_number(words, cursor):
        value = VALUE.get(words[cursor][1], -1)
        cursor += 1
        if value >= 20 and cursor < len(words):
            second = VALUE.get(words[cursor][1], -1)
            if 0 < second < 10:
                cursor += 1
                value += second
        return value, cursor

    lines = []
    for words in sentences:
        if not words:
            continue
        cursor = 0
        if words[cursor][1] == 'the':
            cursor += 1
        count = 1
        if words[cursor][1] == 'next':
            cursor += 1
            if words[cursor][1] == 'line':
                cursor += 1
            else:
                count, cursor = read_number(words, cursor)
                cursor += 1
        elif words[cursor][1] == 'first':
            cursor += 1
            if words[cursor][1] == 'line':
                cursor += 1
            else:
                count, cursor = read_number(words, cursor)
                cursor += 1
        if words[cursor][1] in ('is', 'are'):
            lines.extend([''] * count)
            continue
        cursor += 1
        pieces = []
        while cursor < len(words):
            probe, after_probe = read_number(words, cursor)
            if probe > 1 and after_probe < len(words) and \
                    words[after_probe][1] in ('numbers', 'strings', 'spaces'):
                factor = probe
                designator = words[after_probe][1]
                cursor = after_probe + 1
            else:
                factor = 1
                designator = words[cursor][1]
                cursor += 1
            if designator in ('number', 'numbers'):
                value, cursor = read_number(words, cursor)
                content = ' '.join([str(value)] * factor)
                kind = 'n'
            elif designator in ('string', 'strings'):
                content = words[cursor][1] * factor
                cursor += 1
                kind = 's'
            else:
                content = ' ' * factor
                kind = 'p'
            pieces.append((kind, content))
            if cursor < len(words) and words[cursor][1] == 'followed':
                cursor += 2
            else:
                break
        line = ''
        for index, piece in enumerate(pieces):
            if index > 0 and needs_space(pieces[index - 1][0], piece[0]):
                line += ' '
            line += piece[1]
        lines.extend([line] * count)
    return '\n'.join(lines) + '\n'


def oracle(text):
    return decode(text)


def tokens_of(sentences):
    tokens = []
    for sentence in sentences:
        tokens.extend(TOKEN_PATTERN.findall(sentence))
    return tokens


def random_text(sentences, rng):
    tokens = tokens_of(sentences)
    text = ''
    for index, token in enumerate(tokens):
        if index > 0:
            text += rng.choice([' ', ' ', '\n', '  ', '\n  '])
        text += token
    return text + '\n'


SAMPLE = """The first line contains four
numbers twenty eight. The next
line is empty. The next two
lines contain six strings '-'.
The next line contains number
four followed by number seventy
seven followed by string 'meat'
followed by three strings "!".
"""
SAMPLE_OUT = """28 28 28 28

------
------
4 77 meat!!!
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("The first line is empty.\n") == "\n"
assert oracle("The first line contains number zero.\n") == "0\n"
assert oracle("The first line contains two spaces followed by number nine.\n") == "  9\n"
assert oracle("The first line contains twenty one strings 'A'.\n") == "A" * 21 + "\n"
assert oracle("The first line contains number five followed by string 'x' followed by number six.\n") == "5 x 6\n"
assert oracle("The first line contains string 'a.b' followed by string 'x y'.\n") == "a.bx y\n"
assert number_word(99) == "ninety nine"


def random_groups(rng):
    groups = []
    group_count = rng.randint(1, 4)
    for group_index in range(group_count):
        count = 1 if group_index == 0 else rng.randint(1, 4)
        if rng.random() < 0.15:
            groups.append((count, None))
            continue
        fragments = []
        for _ in range(rng.randint(1, 4)):
            kind = rng.choice('nsp')
            factor = rng.choice([1, 2, 3, 4, 6, 11, 20, 21, 50, 65, 99])
            if kind == 'n':
                obj = rng.choice([0, 1, 2, 5, 9, 10, 17, 28, 77, 90, 99])
            elif kind == 's':
                obj = rng.choice(['-', 'A', '!', 'meat', "John's", '5" tall',
                                  'a.b', 'x y', ''])
            else:
                obj = None
            fragments.append((factor, kind, obj))
        groups.append((count, fragments))
    return groups


def random_block(rng, item_count):
    parts = []
    for _ in range(3):
        sentences, _ = build_case(random_groups(rng))
        parts.extend(sentences)
    return random_text(parts, rng)


def exhaustive_blocks():
    for value in range(100):
        text = "The first line contains number " + number_word(value) + ".\n"
        yield f"n{value:02d}", text


suite = Suite("EXAMPLE", oracle, ROOT, level=2,
              max_input_bytes=1000000, max_output_bytes=1000000)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "The first line is empty.\n",
    "The first line contains string ''.\n",
    "The first line contains space.\n",
    "The first line contains number zero followed by number zero.\n",
    "The first line contains string 'a' followed by string 'b'.\n",
])
suite.add_many("03_boundary", [
    "The first line contains ninety nine strings 'A'.\n",
    "The first line contains ninety nine spaces.\n",
    "The first line contains ninety nine numbers ninety nine.\n",
    "The first line contains number zero followed by string '' followed by space.\n",
    "The first line contains number ninety nine followed by number ninety nine.\n",
])
suite.add_many("04_structured", [
    "The first line contains number zero followed by number one followed by number two.\n",
    "The first line contains twenty one numbers five.\n",
    "The first line contains two strings 'AB' followed by three strings 'C'.\n",
    "The first line contains space followed by space followed by space.\n",
    "The first line contains number five followed by two spaces followed by number six.\n",
    "The first line contains six strings '-'.\n",
    "The first line contains string 'x' followed by number seven followed by string 'y'.\n",
])
suite.add_many("05_adversarial", [
    "The first line contains ninety nine numbers ninety nine followed by ninety nine numbers ninety nine.\n",
    "The first line contains ninety nine strings '~' followed by ninety nine strings '#'.\n",
    "The first line contains number one followed by number two followed by number three followed by number four followed by number five followed by number six.\n",
    "The first line contains ninety nine spaces followed by ninety nine spaces.\n",
])
suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_blocks)

empty_first = "The first line is empty."
empty_next = ["The next line is empty."] * 29999
zero_lines = ["The next line contains number zero."] * 5000
max_input_text = " ".join([empty_first] + empty_next + zero_lines) + "\n"
max_input_expected = "\n".join([""] * 30000 + ["0"] * 5000) + "\n"
suite.add("08_max_input", "mostly_empty_lines", max_input_text,
          expected=max_input_expected)


def repeated_lines(count, line_text, fragment_spec):
    first_sentence = sentence_for(1, fragment_spec, True, False)
    next_sentence = sentence_for(1, fragment_spec, False, False)
    text = " ".join([first_sentence] + [next_sentence] * (count - 1)) + "\n"
    return text, ("\n".join([line_text] * count) + "\n")


output_text, output_expected = repeated_lines(9500, "A" * 99, [(99, 's', 'A')])
suite.add("09_max_output", "long_lines", output_text, expected=output_expected)

suite.add_many("10_format", [
    SAMPLE.replace("\n", "\r\n"),
    "\n\n" + SAMPLE + "\n",
    "The   first\nline\tcontains\tnumber   five.\n",
    "The first line contains number five. The next line contains number six.\n",
    "The first line contains number five .\n",
])
suite.add_many("11_state", [
    repeated_lines(50, "0", [(1, 'n', 0)])[0],
    repeated_lines(50, "A" * 99, [(99, 's', 'A')])[0],
    repeated_lines(50, " ", [(1, 'p', None)])[0],
    repeated_lines(20, "5 6", [(1, 'n', 5), (1, 'n', 6)])[0],
])
numeric_groups = []
for value in range(100):
    numeric_groups.append((1, [(1, 'n', value)]))
numeric_sentences, numeric_expected = build_case(numeric_groups)
numeric_text = " ".join(numeric_sentences) + "\n"
suite.add("12_numeric", "all_number_words", numeric_text, expected=numeric_expected)

long_run_text, long_run_expected = repeated_lines(27000, "0", [(1, 'n', 0)])
suite.add("13_long_run", "many_sentences", long_run_text, expected=long_run_expected)

extreme_a_text, extreme_a_expected = repeated_lines(9000, "A" * 99, [(99, 's', 'A')])
extreme_b_text, extreme_b_expected = repeated_lines(13000, "0", [(1, 'n', 0)])
extreme_text = extreme_a_text + " " + extreme_b_text
extreme_expected = extreme_a_expected + extreme_b_expected
suite.add("14_extreme", "max_input_and_output", extreme_text, expected=extreme_expected)

suite.add("15_envelope", "no_newline",
          "The first line contains number five", raw=True)
suite.add("15_envelope", "tabs",
          "The\tfirst\tline\tcontains\tnumber\tfive.\n", raw=True)
suite.add("15_envelope", "crlf_no_final",
          "The first line contains number five.\r\nThe next line contains string 'x'", raw=True)
suite.add("15_envelope", "leading_spaces",
          "   The first line contains number five.\n", raw=True)
suite.skip("16_recursion", "The statement describes a flat sequence of lines; there is no nesting or recursive chain to test.")
memory_text, memory_expected = repeated_lines(24000, " ", [(1, 'p', None)])
suite.add("17_memory", "max_text", memory_text, expected=memory_expected)
suite.skip("18_precision", "The program copies words and integers exactly; the statement has no floating-point values or rounding.")
suite.skip("19_collision", "The decoder uses token scans and no hash container; the statement defines no keys that could collide.")
suite.add("20_heuristic_trap", "dot_inside_string",
          "The first line contains string 'a.b' followed by number seven.\n")
suite.add("20_heuristic_trap", "wrapped_string",
          "The first line contains string \"John's\npen\".\n",
          expected="John's pen\n", raw=True)
suite.add("20_heuristic_trap", "fourty_spelling",
          "The first line contains number fourty two.\n",
          expected="42\n", raw=True)
suite.add("20_heuristic_trap", "quoted_keyword",
          "The first line contains string 'followed' followed by number five.\n",
          expected="followed 5\n", raw=True)
suite.add("20_heuristic_trap", "first_multiple_lines",
          "The first two lines contain number nine.\n",
          expected="9\n9\n", raw=True)

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
