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

SMALL_WORDS = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven',
               'eight', 'nine', 'ten', 'eleven', 'twelve', 'thirteen',
               'fourteen', 'fifteen', 'sixteen', 'seventeen', 'eighteen',
               'nineteen']
TENS_WORDS = {20: 'twenty', 30: 'thirty', 40: 'forty', 50: 'fifty', 60: 'sixty',
              70: 'seventy', 80: 'eighty', 90: 'ninety'}
SCALES = {'thousand': 1000, 'million': 1000000}
VALUE = {word: index for index, word in enumerate(SMALL_WORDS)}
VALUE.update({word: number for number, word in TENS_WORDS.items()})
VALUE['fourty'] = 40
WORD_CHARS = set(' \t\r\n\v\f.-"\'')


def cardinal(value):
    if value < 0:
        return 'minus ' + cardinal(-value)
    if value < 20:
        return SMALL_WORDS[value]
    if value < 100:
        tens, units = divmod(value, 10)
        text = TENS_WORDS[tens * 10]
        return text + (' ' + SMALL_WORDS[units] if units else '')
    if value < 1000:
        hundreds, rest = divmod(value, 100)
        text = SMALL_WORDS[hundreds] + ' hundred'
        return text + (' ' + cardinal(rest) if rest else '')
    if value < 1000000:
        thousands, rest = divmod(value, 1000)
        text = cardinal(thousands) + ' thousand'
        return text + (' ' + cardinal(rest) if rest else '')
    millions, rest = divmod(value, 1000000)
    text = cardinal(millions) + ' million'
    return text + (' ' + cardinal(rest) if rest else '')


def number_word(value):
    return cardinal(value)


def trim_word(raw):
    start = 0
    end = len(raw)
    while start < end and not raw[start].isalpha():
        start += 1
    while end > start and not raw[end - 1].isalpha():
        end -= 1
    return raw[start:end].lower()


def scan_sentences(text):
    sentences = []
    current = []
    at = 0
    length = len(text)
    while at < length:
        char = text[at]
        if char in ' \t\r\n\v\f':
            at += 1
        elif char == '.':
            sentences.append(current)
            current = []
            at += 1
        elif char in '"\'':
            quote = char
            at += 1
            chars = []
            while at < length and text[at] != quote:
                inner = text[at]
                if inner != '\r':
                    chars.append(' ' if inner == '\n' else inner)
                at += 1
            if at < length:
                at += 1
            current.append((1, ''.join(chars)))
        else:
            start = at
            while at < length and text[at] not in WORD_CHARS:
                at += 1
            word = trim_word(text[start:at])
            if word:
                current.append((0, word))
            if at < length and text[at] == '-':
                at += 1
    if current:
        sentences.append(current)
    return sentences


def spoken(run):
    total = 0
    current = 0
    for word in run:
        if word == 'hundred':
            current = (current or 1) * 100
        elif word in SCALES:
            total += (current or 1) * SCALES[word]
            current = 0
        elif word != 'and':
            current += VALUE[word]
    return total + current


def read_number(words, at):
    start = at
    negative = False
    if at < len(words) and words[at][0] == 0 and words[at][1] in ('minus', 'negative'):
        negative = True
        at += 1
    run = []
    while at < len(words) and words[at][0] == 0 and (
            words[at][1] in VALUE or words[at][1] in SCALES or words[at][1] in ('hundred', 'and')):
        run.append(words[at][1])
        at += 1
    if not any(word != 'and' for word in run):
        return None, start
    number = spoken(run)
    return (-number if negative else number), at


def designator_of(word):
    if word in ('number', 'numbers'):
        return 'n'
    if word in ('string', 'strings'):
        return 's'
    if word in ('space', 'spaces'):
        return 'p'
    return None


def needs_space(previous_kind, current_kind):
    return ((previous_kind == 'n' and current_kind in ('n', 's')) or
            (previous_kind == 's' and current_kind == 'n'))


def parse_sequence(words, at):
    pieces = []
    while at < len(words):
        if words[at][0] == 0 and words[at][1] in ('a', 'an'):
            after_article = at + 1
            if after_article < len(words) and words[after_article][0] == 0 and \
                    designator_of(words[after_article][1]) is not None:
                at = after_article
        factor = 1
        value, after = read_number(words, at)
        if value is not None and value >= 0 and after < len(words) and \
                words[after][0] == 0 and designator_of(words[after][1]) is not None:
            factor = value
            designator = designator_of(words[after][1])
            at = after + 1
        elif at < len(words) and words[at][0] == 0 and designator_of(words[at][1]) is not None:
            designator = designator_of(words[at][1])
            at += 1
        else:
            break
        if designator == 'n':
            number, after = read_number(words, at)
            if number is None:
                content = '0'
            else:
                content = str(number)
                at = after
            text = ' '.join([content] * factor)
        elif designator == 's':
            content = ''
            if at < len(words) and words[at][0] == 1:
                content = words[at][1]
                at += 1
            text = content * factor
        else:
            text = ' ' * factor
        if factor > 0:
            pieces.append((designator, text))
        if at < len(words) and words[at][0] == 0 and words[at][1] == 'followed':
            at += 1
            if at < len(words) and words[at][0] == 0 and words[at][1] == 'by':
                at += 1
        else:
            break
    line = ''
    for index, (kind, text) in enumerate(pieces):
        if index > 0 and needs_space(pieces[index - 1][0], kind):
            line += ' '
        line += text
    return line, at


def decode(text):
    lines = []
    for words in scan_sentences(text):
        if not words:
            continue
        at = 0
        if words[0][0] == 0 and words[0][1] == 'the':
            at = 1
        line_at = None
        for index in range(at, len(words)):
            if words[index][0] == 0 and words[index][1] in ('line', 'lines'):
                line_at = index
                break
        count = 1
        if line_at is None:
            body = at
        else:
            for start in range(at, line_at):
                value, after = read_number(words, start)
                if value is not None and value >= 0 and after == line_at:
                    count = value
                    break
            body = line_at + 1
        if body >= len(words) or words[body][0] != 0:
            continue
        verb = words[body][1]
        repeat = max(count, 0)
        if verb in ('is', 'are'):
            lines.extend([''] * repeat)
        elif verb in ('contains', 'contain'):
            line, _ = parse_sequence(words, body + 1)
            lines.extend([line] * repeat)
    return ''.join(line + '\n' for line in lines)


def oracle(text):
    return decode(text)


def sentence_for(count, fragments, first, empty, style):
    head = header_for(count, first, style)
    if empty:
        return head + (' is empty.' if count == 1 else ' are empty.')
    body, designators = body_for(fragments)
    return head + (' contains ' if count == 1 else ' contain ') + designators + '.'


def header_for(count, first, style):
    if first:
        return 'The first line' if count == 1 else 'The first ' + number_word(count) + ' lines'
    if count == 1:
        choices = ['The next line', 'The last line', 'The following line', 'The second line']
    else:
        word = number_word(count)
        choices = ['The next ' + word + ' lines', 'The following ' + word + ' lines',
                   'Each of the next ' + word + ' lines', 'The last ' + word + ' lines']
    return choices[style % len(choices)]


def fragment(factor, kind, obj):
    if kind == 'n':
        text = ' '.join([str(obj)] * factor)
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


def body_for(fragments):
    pieces = [fragment(*item) for item in fragments]
    body = ''
    for index, piece in enumerate(pieces):
        if index > 0 and needs_space(pieces[index - 1][2], piece[2]):
            body += ' '
        body += piece[1]
    designators = ' followed by '.join(piece[0] for piece in pieces)
    return body, designators


def build_case(groups):
    sentences = []
    expected_lines = []
    for group_index, (count, fragments) in enumerate(groups):
        first = group_index == 0
        style = 0 if first else group_index % 4
        if fragments is None:
            sentences.append(sentence_for(count, None, first, True, style))
            expected_lines.extend([''] * count)
        else:
            body, _ = body_for(fragments)
            sentences.append(sentence_for(count, fragments, first, False, style))
            expected_lines.extend([body] * count)
    return sentences, '\n'.join(expected_lines) + '\n'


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
                obj = rng.choice([0, 1, 2, 5, 9, 10, 17, 28, 77, 90, 99, 100,
                                  105, 999, 1000, 2040])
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


def random_text(sentences, rng):
    tokens = []
    for sentence in sentences:
        tokens.extend(tokenize_phrase(sentence))
    text = ''
    for index, token in enumerate(tokens):
        if index > 0:
            text += rng.choice([' ', ' ', '\n', '  ', '\n  '])
        text += token
    return text + '\n'


def tokenize_phrase(sentence):
    tokens = []
    at = 0
    while at < len(sentence):
        char = sentence[at]
        if char in '"\'':
            quote = char
            at += 1
            start = at
            while at < len(sentence) and sentence[at] != quote:
                at += 1
            tokens.append(sentence[start - 1:at + 1])
            at += 1
        elif char == ' ':
            at += 1
        else:
            start = at
            while at < len(sentence) and sentence[at] != ' ':
                at += 1
            tokens.append(sentence[start:at])
    return tokens


def exhaustive_blocks():
    for value in range(100):
        text = 'The first line contains number ' + number_word(value) + '.\n'
        yield 'n{:02d}'.format(value), text


def repeated_lines(count, line_text, fragment_spec):
    first_sentence = sentence_for(1, fragment_spec, True, False, 0)
    next_sentence = sentence_for(1, fragment_spec, False, False, 1)
    text = ' '.join([first_sentence] + [next_sentence] * (count - 1)) + '\n'
    return text, ('\n'.join([line_text] * count) + '\n')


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
assert oracle('The first line is empty.\n') == '\n'
assert oracle('The first line contains number zero.\n') == '0\n'
assert oracle('The first line contains two spaces followed by number nine.\n') == '  9\n'
assert oracle("The first line contains twenty one strings 'A'.\n") == 'A' * 21 + '\n'
assert oracle("The first line contains number five followed by string 'x' followed by number six.\n") == '5 x 6\n'
assert oracle("The first line contains string 'a.b' followed by string 'x y'.\n") == 'a.bx y\n'
assert number_word(99) == 'ninety nine'
assert oracle('The last line is empty.\n') == '\n'
assert oracle('The last line contains number five.\n') == '5\n'
assert oracle('The second line contains number five.\n') == '5\n'
assert oracle('The following three lines contain number five.\n') == '5\n5\n5\n'
assert oracle('Each of the next five lines contains number five.\n') == '5\n' * 5
assert oracle('The first line contains one number four.\n') == '4\n'
assert oracle("The first line contains one string 'x'.\n") == 'x\n'
assert oracle('The first line contains one space.\n') == ' \n'
assert oracle('The first line contains zero spaces.\n') == '\n'
assert oracle('The first line contains zero numbers four.\n') == '\n'
assert oracle('The first line contains number minus five.\n') == '-5\n'
assert oracle('The first line contains number negative five.\n') == '-5\n'
assert oracle('The first line contains number one hundred five.\n') == '105\n'
assert oracle('The first line contains number two thousand forty.\n') == '2040\n'
assert oracle('The first line contains number one hundred and five.\n') == '105\n'
assert oracle('The first line contains number twenty-eight.\n') == '28\n'
assert oracle('The first line contains number fourty two.\n') == '42\n'
assert oracle('The first line contains a number four.\n') == '4\n'
assert oracle('The first line contains number nine hundred ninety-nine million nine hundred ninety-nine thousand nine hundred ninety-nine.\n') == '999999999\n'
assert oracle("The next two lines contain number five followed by string 'x'.\n") == '5 x\n5 x\n'
assert oracle('The first line contains number five followed by zero spaces followed by number six.\n') == '5 6\n'
assert oracle('The first line contains ninety nine numbers ninety nine.\n') == ' '.join(['99'] * 99) + '\n'
assert oracle('The first line contains three numbers four followed by two spaces followed by number five.\n') == '4 4 4  5\n'

suite = Suite('EXAMPLE', oracle, ROOT, level=2,
              max_input_bytes=1000000, max_output_bytes=1000000)
suite.sample(SAMPLE)
suite.add_many('02_tiny', [
    'The first line is empty.\n',
    "The first line contains string ''.\n",
    'The first line contains space.\n',
    'The first line contains number zero followed by number zero.\n',
    "The first line contains string 'a' followed by string 'b'.\n",
])
suite.add_many('03_boundary', [
    "The first line contains ninety nine strings 'A'.\n",
    'The first line contains ninety nine spaces.\n',
    'The first line contains ninety nine numbers ninety nine.\n',
    "The first line contains number zero followed by string '' followed by space.\n",
    'The first line contains number ninety nine followed by number ninety nine.\n',
])
suite.add_many('04_structured', [
    'The first line contains number zero followed by number one followed by number two.\n',
    'The first line contains twenty one numbers five.\n',
    "The first line contains two strings 'AB' followed by three strings 'C'.\n",
    'The first line contains space followed by space followed by space.\n',
    'The first line contains number five followed by two spaces followed by number six.\n',
    "The first line contains six strings '-'.\n",
    "The first line contains string 'x' followed by number seven followed by string 'y'.\n",
    'The last line contains number five.\n',
    'The second line contains number five.\n',
    'The following three lines contain number five.\n',
    'Each of the next five lines contains number five.\n',
    'The first line contains one number four.\n',
    "The first line contains one string 'x'.\n",
    'The first line contains one space.\n',
    'The first line contains zero spaces.\n',
    'The first line contains zero numbers four.\n',
    'The first line contains number minus five.\n',
    'The first line contains number one hundred five.\n',
    'The first line contains a number four.\n',
])
suite.add_many('05_adversarial', [
    'The first line contains ninety nine numbers ninety nine followed by ninety nine numbers ninety nine.\n',
    "The first line contains ninety nine strings '~' followed by ninety nine strings '#'.\n",
    "The first line contains number one followed by number two followed by number three followed by number four followed by number five followed by number six.\n",
    'The first line contains ninety nine spaces followed by ninety nine spaces.\n',
    'The following four lines contain ninety nine numbers ninety nine followed by ninety nine spaces.\n',
])
suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_blocks)

empty_first = 'The first line is empty.'
empty_next = ['The next line is empty.'] * 31000
zero_lines = ['The next line contains number zero.'] * 5000
max_input_text = ' '.join([empty_first] + empty_next + zero_lines) + '\n'
max_input_expected = '\n'.join([''] * 31001 + ['0'] * 5000) + '\n'
suite.add('08_max_input', 'mostly_empty_lines', max_input_text,
          expected=max_input_expected)

output_text, output_expected = repeated_lines(9500, 'A' * 99, [(99, 's', 'A')])
suite.add('09_max_output', 'long_lines', output_text, expected=output_expected)

suite.add_many('10_format', [
    SAMPLE.replace('\n', '\r\n'),
    '\n\n' + SAMPLE + '\n',
    'The   first\nline\tcontains\tnumber   five.\n',
    'The first line contains number five. The next line contains number six.\n',
    'The first line contains number five .\n',
    "The following two lines contain number five followed by string 'x'.\n",
])
suite.add_many('11_state', [
    repeated_lines(50, '0', [(1, 'n', 0)])[0],
    repeated_lines(50, 'A' * 99, [(99, 's', 'A')])[0],
    repeated_lines(50, ' ', [(1, 'p', None)])[0],
    repeated_lines(20, '5 6', [(1, 'n', 5), (1, 'n', 6)])[0],
])
numeric_groups = [(1, [(1, 'n', value)]) for value in range(100)]
for extra in (100, 105, 999, 1000, 2470, 123456789, 999999999, -5, -99, -1000):
    numeric_groups.append((1, [(1, 'n', extra)]))
numeric_sentences, numeric_expected = build_case(numeric_groups)
numeric_text = ' '.join(numeric_sentences) + '\n'
suite.add('12_numeric', 'all_number_words', numeric_text, expected=numeric_expected)

long_run_text, long_run_expected = repeated_lines(26000, '0', [(1, 'n', 0)])
suite.add('13_long_run', 'many_sentences', long_run_text, expected=long_run_expected)

extreme_a_text, extreme_a_expected = repeated_lines(8800, 'A' * 99, [(99, 's', 'A')])
extreme_b_text, extreme_b_expected = repeated_lines(12500, '0', [(1, 'n', 0)])
extreme_text = extreme_a_text + ' ' + extreme_b_text
extreme_expected = extreme_a_expected + extreme_b_expected
suite.add('14_extreme', 'max_input_and_output', extreme_text, expected=extreme_expected)

suite.add('15_envelope', 'no_newline',
          'The first line contains number five', raw=True)
suite.add('15_envelope', 'tabs',
          'The\tfirst\tline\tcontains\tnumber\tfive.\n', raw=True)
suite.add('15_envelope', 'crlf_no_final',
          "The first line contains number five.\r\nThe next line contains string 'x'",
          raw=True)
suite.add('15_envelope', 'leading_spaces',
          '   The first line contains number five.\n', raw=True)
suite.skip('16_recursion', 'The statement describes a flat sequence of lines; there is no nesting or recursive chain to test.')
memory_text, memory_expected = repeated_lines(23000, ' ', [(1, 'p', None)])
suite.add('17_memory', 'max_text', memory_text, expected=memory_expected)
suite.skip('18_precision', 'The program copies words and integers exactly; the statement has no floating-point values or rounding.')
suite.skip('19_collision', 'The decoder uses token scans and no hash container; the statement defines no keys that could collide.')
suite.add('20_heuristic_trap', 'dot_inside_string',
          "The first line contains string 'a.b' followed by number seven.\n")
suite.add('20_heuristic_trap', 'wrapped_string',
          'The first line contains string "John\'s\npen".\n',
          expected="John's pen\n", raw=True)
suite.add('20_heuristic_trap', 'fourty_spelling',
          'The first line contains number fourty two.\n',
          expected='42\n', raw=True)
suite.add('20_heuristic_trap', 'quoted_keyword',
          "The first line contains string 'followed' followed by number five.\n",
          expected='followed 5\n', raw=True)
suite.add('20_heuristic_trap', 'first_multiple_lines',
          'The first two lines contain number nine.\n',
          expected='9\n9\n', raw=True)
suite.add('20_heuristic_trap', 'hundred_phrase',
          'The first line contains number nine hundred ninety-nine million nine hundred ninety-nine thousand nine hundred ninety-nine.\n',
          expected='999999999\n', raw=True)
suite.add('20_heuristic_trap', 'one_designator',
          'The first line contains one number four followed by one string "x".\n',
          expected='4 x\n', raw=True)
suite.add('20_heuristic_trap', 'zero_designator',
          'The first line contains zero numbers four followed by number five.\n',
          expected='5\n', raw=True)
suite.add('20_heuristic_trap', 'minus_value',
          'The first line contains number minus one hundred five.\n',
          expected='-105\n', raw=True)
suite.add('20_heuristic_trap', 'last_line_header',
          'The last line contains number five followed by string "x".\n',
          expected='5 x\n', raw=True)

report = suite.write()
print('{} cases across {} classes'.format(
    report['case_count'], len(set(case['class'] for case in report['cases']))))
