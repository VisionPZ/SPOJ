import os
import random


def process(input_text):
    output = []
    processing = True
    i = 0
    while i < len(input_text):
        c = input_text[i]
        if not processing:
            if c == '\\' and i + 1 < len(input_text) and input_text[i + 1] == '*':
                processing = True
                i += 2
                continue
            output.append(c)
            i += 1
            continue
        if c != '\\':
            output.append(c)
            i += 1
            continue
        if i + 1 >= len(input_text):
            output.append('\\')
            i += 1
            continue
        next_c = input_text[i + 1]
        if next_c == 'b' or next_c == 'i':
            i += 2
        elif next_c == 's':
            j = i + 2
            has_digit = False
            has_dot = False
            while j < len(input_text):
                d = input_text[j]
                if '0' <= d <= '9':
                    has_digit = True
                    j += 1
                elif d == '.' and not has_dot:
                    has_dot = True
                    j += 1
                else:
                    break
            i = j
        elif next_c == '*':
            processing = False
            i += 2
        else:
            output.append(next_c)
            i += 2
    return ''.join(output)


def emit(name, lines):
    in_text = '\n'.join(lines) + '\n'
    with open(os.path.join('in', f'{name}.txt'), 'w', encoding='utf-8') as fin:
        fin.write(in_text)
    out_text = process(in_text)
    with open(os.path.join('out', f'{name}.out'), 'w', encoding='utf-8') as fout:
        fout.write(out_text)


def main():
    os.makedirs('in', exist_ok=True)
    os.makedirs('out', exist_ok=True)

    sample = [
        '\\s18.\\bMARKUP sample\\b\\s',
        '\\*For bold statements use the \\b command.\\*',
        'If you wish to \\iemphasize\\i something use the \\\\i command.',
        'For titles use \\s14BIG\\s font sizes, 14 points usually works well.',
        'Remember that all of the commands toggle except for the \\\\s command.',
    ]
    emit('1_sample', sample)

    edges = [
        '',
        '\\*plain text with \\b and \\i and \\\\stuff\\*',
        '\\\\\\\\\\*\\\\\\b',
        '\\s',
        '\\s0',
        '\\s.5',
        '\\s1.',
        '\\s1.5',
        '\\b\\i\\*test\\*\\b',
        '\\*\\b\\bbold\\* should be \\b literal',
        '\\\\\\bmarkup\\b\\\\',
        'no markup at all here',
        '\\b\\b\\b\\b\\i\\i\\i\\i',
    ]
    emit('2_edges', edges)

    rng = random.Random(20260101)

    def rand_markup(length):
        chars = []
        for _ in range(length):
            choice = rng.random()
            if choice < 0.8:
                chars.append(rng.choice('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.,!? '))
            elif choice < 0.85:
                chars.append('\\b')
            elif choice < 0.90:
                chars.append('\\i')
            elif choice < 0.95:
                chars.append('\\s')
            elif choice < 0.97:
                chars.append(f'\\s{rng.randint(1, 72)}')
            elif choice < 0.98:
                chars.append('\\.5')
            elif choice < 0.99:
                chars.append('\\*')
            else:
                chars.append('\\\\')
        return ''.join(chars)

    wide_lines = [rand_markup(rng.randint(50, 200)) for _ in range(200)]
    emit('3_wide', wide_lines)

    rand_lines = [rand_markup(rng.randint(10, 300)) for _ in range(500)]
    emit('4_random', rand_lines)

    io_lines = [rand_markup(rng.randint(20, 80)) for _ in range(20000)]
    emit('5_io', io_lines)


if __name__ == '__main__':
    main()