import random
import sys
import pathlib


def is_java(ident):
    if not ident:
        return False
    if not ('a' <= ident[0] <= 'z'):
        return False
    for c in ident:
        if c not in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ':
            return False
    return True


def is_cpp(ident):
    if not ident:
        return False
    if ident[0] == '_' or ident[-1] == '_':
        return False
    if '__' in ident:
        return False
    for c in ident:
        if c not in 'abcdefghijklmnopqrstuvwxyz_':
            return False
    return True


def to_cpp(ident):
    result = []
    for c in ident:
        if 'A' <= c <= 'Z':
            result.append('_')
            result.append(chr(ord(c) - ord('A') + ord('a')))
        else:
            result.append(c)
    return ''.join(result)


def to_java(ident):
    result = []
    next_cap = False
    for c in ident:
        if c == '_':
            next_cap = True
        else:
            if next_cap:
                result.append(chr(ord(c) - ord('a') + ord('A')))
                next_cap = False
            else:
                result.append(c)
    return ''.join(result)


def solve_one(ident):
    if is_java(ident) and is_cpp(ident):
        return to_cpp(ident)
    if is_java(ident):
        return to_cpp(ident)
    if is_cpp(ident):
        return to_java(ident)
    return "Error!"


def expected(data):
    lines = data.rstrip('\n').split('\n')
    answers = []
    for line in lines:
        line = line.strip()
        answers.append(solve_one(line))
    return '\n'.join(answers) + '\n'


def sample_input():
    return "long_and_mnemonic_identifier\nanotherExample\ni\nbad_Style\n"


def edges():
    cases = [
        "a",
        "_a",
        "a_",
        "a__b",
        "a_b",
        "A",
        "AB",
        "aB",
        "aBC",
        "nEERC",
        "",
        "singleword",
        "single_word",
        "already_snake",
        "alreadyCamel",
        "testTest",
        "x_y_z",
        "XYZ",
        "xYz",
        "_",
        "__",
        "a_b_c",
        "aBcDe",
        "hello",
        "helloWorld",
        "hello_world",
        "bad_style",
        "Bad_Style",
        "BAD_STYLE",
        "badStyle",
        "badstyle",
    ]
    return '\n'.join(cases) + '\n'


def random_cases(count, seed):
    rng = random.Random(seed)
    cases = []
    words = [
        "alpha", "beta", "gamma", "delta", "epsilon", "zeta", "eta", "theta",
        "iota", "kappa", "lambda", "mu", "nu", "xi", "omicron", "pi",
        "rho", "sigma", "tau", "upsilon", "phi", "chi", "psi", "omega",
        "one", "two", "three", "four", "five", "six", "seven", "eight",
        "nine", "ten", "red", "blue", "green", "yellow", "black", "white",
        "cat", "dog", "bird", "fish", "bear", "wolf", "deer", "fox",
        "run", "walk", "jump", "swim", "fly", "crawl", "dance", "sing",
        "big", "small", "fast", "slow", "hot", "cold", "old", "new",
        "test", "data", "code", "file", "read", "write", "open", "close",
    ]
    for _ in range(count):
        style = rng.choice(['java', 'cpp', 'error'])
        if style == 'java':
            word_count = rng.randint(1, 5)
            ident = rng.choice(words)
            for _ in range(1, word_count):
                w = rng.choice(words)
                ident += w[0].upper() + w[1:]
            cases.append(ident)
        elif style == 'cpp':
            word_count = rng.randint(1, 5)
            ident = '_'.join(rng.choice(words) for _ in range(word_count))
            cases.append(ident)
        else:
            error_type = rng.choice(['leading_under', 'trailing_under',
                                     'double_under', 'upper', 'upper_under',
                                     'digit_trick'])
            if error_type == 'leading_under':
                cases.append('_' + rng.choice(words))
            elif error_type == 'trailing_under':
                cases.append(rng.choice(words) + '_')
            elif error_type == 'double_under':
                w1 = rng.choice(words)
                w2 = rng.choice(words)
                cases.append(w1 + '__' + w2)
            elif error_type == 'upper':
                cases.append('A' + rng.choice(words))
            elif error_type == 'upper_under':
                w1 = rng.choice(words)
                w2 = rng.choice(words)
                cases.append(w1 + '_' + w2[0].upper() + w2[1:])
            else:
                cases.append(rng.choice(words) + '123')
    return '\n'.join(cases) + '\n'


def io_max():
    cases = []
    words = ["a", "b", "c", "x", "y", "z", "ab", "cd", "ef"]
    for _ in range(10000):
        style = random.choice(['java', 'cpp'])
        if style == 'java':
            word_count = random.randint(1, 8)
            ident = random.choice(words)
            for _ in range(1, word_count):
                w = random.choice(words)
                ident += w[0].upper() + w[1:]
            cases.append(ident)
        else:
            word_count = random.randint(1, 8)
            ident = '_'.join(random.choice(words) for _ in range(word_count))
            cases.append(ident)
    return '\n'.join(cases) + '\n'


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "write"
    if mode == "expected":
        sys.stdout.write(expected(sys.stdin.read()))
    elif mode == "write":
        pathlib.Path("in").mkdir(exist_ok=True)
        pathlib.Path("out").mkdir(exist_ok=True)
        cases = [("1_sample", sample_input()), ("2_edges", edges()),
                 ("3_random", random_cases(5000, 42)),
                 ("4_io", io_max())]
        for name, data in cases:
            pathlib.Path("in/{}.txt".format(name)).write_text(data)
            pathlib.Path("out/{}.out".format(name)).write_text(expected(data))
        print("cases written")
    else:
        raise SystemExit("unknown mode")