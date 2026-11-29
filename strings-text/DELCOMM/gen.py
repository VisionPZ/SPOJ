#!/usr/bin/env python3
import random
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def parse_datasets(text):
    lines = text.split('\n')
    dataset_total = int(lines[0].strip())
    datasets = []
    current = []
    for line in lines[1:]:
        if line.strip() == '':
            if current:
                datasets.append(current)
                current = []
            continue
        current.append(line)
    if current:
        datasets.append(current)
    assert len(datasets) == dataset_total
    return datasets


def split_name(token):
    body = token[1:]
    if '.' in body:
        name, ext = body.split('.', 1)
    else:
        name, ext = body, ''
    return name, ext


def fits(value, mask):
    for char_pos, symbol in enumerate(mask):
        if symbol == '*':
            return True
        if char_pos >= len(value) or (symbol != '?' and symbol != value[char_pos]):
            return False
    return len(value) == len(mask)


def create_mask(strings):
    result = []
    for char_pos in range(8):
        if any(len(s) <= char_pos for s in strings):
            if not all(len(s) <= char_pos for s in strings):
                result.append('*')
            break
        chars = set(s[char_pos] for s in strings)
        result.append(chars.pop() if len(chars) == 1 else '?')
    else:
        return ''.join(result)
    return ''.join(result)


def generalizations(base):
    masks = set()
    for star_start in range(len(base) + 1):
        prefix = base[:star_start]
        for bits in product([0, 1], repeat=len(prefix)):
            widened = ''.join('?' if bit else char for bit, char in zip(bits, prefix))
            masks.add(widened + ('*' if star_start < len(base) else ''))
    masks.add('*')
    return masks


def oracle(text):
    datasets = parse_datasets(text)
    answers = []
    for dataset in datasets:
        deleted = [split_name(token) for token in dataset if token[0] == '-']
        kept = [split_name(token) for token in dataset if token[0] == '+']
        base_name = create_mask([name for name, ext in deleted])
        base_ext = create_mask([ext for name, ext in deleted])
        best_score = (-1, -1, -1, -1, 0)
        best_pair = None
        for name_mask in generalizations(base_name):
            for ext_mask in generalizations(base_ext):
                if all(fits(name, name_mask) and fits(ext, ext_mask)
                       for name, ext in deleted) and not any(
                       fits(name, name_mask) and fits(ext, ext_mask)
                       for name, ext in kept):
                    score = (1 if name_mask == '*' else 0,
                             name_mask.count('?') + name_mask.count('*'),
                             1 if ext_mask == '*' else 0,
                             ext_mask.count('?') + ext_mask.count('*'),
                             -len(name_mask) - len(ext_mask))
                    pair = (name_mask, ext_mask)
                    if score > best_score or (score == best_score and pair < best_pair):
                        best_score = score
                        best_pair = pair
        answer = 'DEL %s.%s' % best_pair if best_pair else None
        answers.append(answer if answer else 'IMPOSSIBLE')
    return '\n\n'.join(answers) + '\n'


SAMPLE_IN = "\n".join([
    "1", "", "-BP.EXE", "-BPC.EXE", "+TURBO.EXE", "",
]) + "\n"
SAMPLE_OUT = "DEL ?P*.*\n"
assert oracle(SAMPLE_IN) == SAMPLE_OUT
assert fits('BP', '?P*') and fits('BPC', '?P*') and not fits('TURBO', '?P*')
assert fits('BP', '*') and fits('EXE', '*')
assert oracle("\n".join(["1", "", "-FILE.PAS", ""]) + "\n") == "DEL *.*\n"
assert oracle("\n".join(["1", "", "-AB", "-AC", "+AD", ""]) + "\n") == "IMPOSSIBLE\n"


def as_input(datasets):
    parts = [str(len(datasets))]
    for dataset in datasets:
        parts.append('')
        parts.extend(dataset)
    return '\n'.join(parts) + '\n'


rng = random.Random(20261129)


def random_dataset():
    names = set()
    dataset = []
    for _ in range(rng.randint(1, 6)):
        prefix = ''.join(rng.choice('ABC01') for _ in range(rng.randint(1, 3)))
        ext = ''.join(rng.choice('XY1') for _ in range(rng.randint(0, 2)))
        full = prefix + ('.' + ext if ext else '')
        if full in names:
            continue
        names.add(full)
        dataset.append(rng.choice(['-', '+']) + full)
    if not any(token[0] == '-' for token in dataset):
        dataset[0] = '-' + dataset[0][1:]
    return dataset


def write(name, datasets, input_text=None, output_text=None):
    if input_text is None:
        input_text = as_input(datasets)
    if output_text is None:
        output_text = oracle(input_text)
    (ROOT / 'in' / (name + '.txt')).write_text(input_text)
    (ROOT / 'out' / (name + '.out')).write_text(output_text)


(ROOT / 'in').mkdir(exist_ok=True)
(ROOT / 'out').mkdir(exist_ok=True)

write('1_sample', [], SAMPLE_IN, SAMPLE_OUT)
write('2_edges', [
    ['-FILE.PAS'],
    ['-ABCDEFGH.XYZ', '+ABCDEFGH.XYZ'],
    ['-A.A', '+A.B'],
    ['-BP.EXE', '-BPC.EXE', '+TURBO.EXE'],
    ['-AB', '-AC', '+AD'],
])
write('3_wide', [
    ['-' + 'A' * 8 + '.1', '-' + 'A' * 8 + '.2', '+' + 'B' * 8 + '.1'],
    ['-ABC.XY', '-ABD.XY', '+ABE.XZ', '+ABF.XZ'],
] * 3)
write('4_random', [random_dataset() for _ in range(12)])
write('5_io', [random_dataset() for _ in range(30)])
