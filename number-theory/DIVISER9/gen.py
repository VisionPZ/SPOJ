#!/usr/bin/env python3
import math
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

sys.setrecursionlimit(10000)

CODE = "DIVISER9"
MOD = 1000000007
MAX_N = 10 ** 14
BRUTE_LIMIT = 10 ** 6
EXACT_LIMIT = 200000
SAMPLE = "3\n1024\n"

ODD_PRIMES = []
candidate_prime = 3
while len(ODD_PRIMES) < 64:
    if all(candidate_prime % divisor for divisor in range(2, int(candidate_prime ** 0.5) + 1)):
        ODD_PRIMES.append(candidate_prime)
    candidate_prime += 2


def is_probable_prime(value):
    if value < 2:
        return False
    for prime in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if value % prime == 0:
            return value == prime
    odd_part = value - 1
    twos = 0
    while odd_part % 2 == 0:
        odd_part //= 2
        twos += 1
    for base in (2, 3, 5, 7, 11, 13, 17):
        witness = pow(base, odd_part, value)
        if witness in (1, value - 1):
            continue
        for _ in range(twos - 1):
            witness = witness * witness % value
            if witness == value - 1:
                break
        else:
            return False
    return True


def pollard_factor(value):
    if value % 2 == 0:
        return 2
    if value % 3 == 0:
        return 3
    constant = 1
    while True:
        slow = fast = 2
        divisor = 1
        while divisor == 1:
            slow = (slow * slow + constant) % value
            fast = (fast * fast + constant) % value
            fast = (fast * fast + constant) % value
            divisor = math.gcd(abs(slow - fast), value)
        if divisor != value:
            return divisor
        constant += 1


def prime_factor_list(value):
    if value == 1:
        return []
    if is_probable_prime(value):
        return [value]
    divisor = pollard_factor(value)
    return prime_factor_list(divisor) + prime_factor_list(value // divisor)


def factorize(value):
    factors = {}
    for prime in prime_factor_list(value):
        factors[prime] = factors.get(prime, 0) + 1
    return sorted(factors.items())


def divisors_of(factors):
    divisors = [1]
    for prime, exponent in factors:
        divisors = [divisor * prime ** power
                    for divisor in divisors for power in range(exponent + 1)]
    return sorted(divisors)


def brute_table(limit):
    counts = [0] * (limit + 1)
    for divisor in range(1, limit + 1, 2):
        for multiple in range(divisor, limit + 1, 2 * divisor):
            counts[multiple] += 1
    smallest = {}
    for number in range(1, limit + 1, 2):
        count = counts[number]
        if count and count not in smallest:
            smallest[count] = number
    return smallest


BRUTE = brute_table(BRUTE_LIMIT)


def exact_min(value):
    divisors = divisors_of(factorize(value))
    best = [None]

    def search(remaining, max_factor, prime_index, current):
        if best[0] is not None and current >= best[0]:
            return
        if remaining == 1:
            best[0] = current
            return
        for factor in divisors:
            if factor < 2:
                continue
            if factor > max_factor:
                break
            if remaining % factor:
                continue
            reduced = remaining // factor
            search(reduced, min(factor, reduced), prime_index + 1,
                   current * ODD_PRIMES[prime_index] ** (factor - 1))

    search(value, value, 0, 1)
    return best[0]


def log_min(value):
    all_divisors = divisors_of(factorize(value))
    divisor_cache = {value: all_divisors}
    odd_logs = [math.log(prime) for prime in ODD_PRIMES]
    best_log = [math.inf]
    best_chain = [None]
    chosen = []

    def sub_divisors(remaining):
        if remaining not in divisor_cache:
            divisor_cache[remaining] = [divisor for divisor in all_divisors
                                        if remaining % divisor == 0]
        return divisor_cache[remaining]

    def search(remaining, max_factor, prime_index, log_sum):
        if log_sum >= best_log[0]:
            return
        if remaining == 1:
            best_log[0] = log_sum
            best_chain[0] = tuple(chosen)
            return
        for factor in sub_divisors(remaining):
            if factor < 2:
                continue
            if factor > max_factor:
                break
            reduced = remaining // factor
            chosen.append(factor)
            search(reduced, min(factor, reduced), prime_index + 1,
                   log_sum + (factor - 1) * odd_logs[prime_index])
            chosen.pop()

    search(value, value, 0, 0.0)
    return best_chain[0]


def chain_answer(chain):
    answer = 1
    for index, factor in enumerate(chain):
        answer = answer * pow(ODD_PRIMES[index], factor - 1, MOD) % MOD
    return answer


ANSWER_CACHE = {}


def answer_of(value):
    if value in ANSWER_CACHE:
        return ANSWER_CACHE[value]
    if value in BRUTE:
        answer = BRUTE[value] % MOD
    elif value <= EXACT_LIMIT:
        answer = exact_min(value) % MOD
    else:
        answer = chain_answer(log_min(value))
    ANSWER_CACHE[value] = answer
    return answer


def oracle(text):
    answers = []
    for token in text.split():
        value = int(token)
        if value <= 0:
            continue
        answers.append(str(answer_of(value)))
    return "\n".join(answers) + "\n"


def case_text(values):
    return "".join(f"{value}\n" for value in values)


def nine_digit_block(seed, count=100, low=1):
    rng = random.Random(seed)
    chosen = []
    seen = set()
    while len(chosen) < count:
        value = rng.randrange(low, MAX_N)
        if value in seen:
            continue
        seen.add(value)
        answer = answer_of(value)
        if 10 ** 8 <= answer < 10 ** 9:
            chosen.append(value)
    return chosen


def main():
    assert oracle(SAMPLE) == "9\n97947700\n"
    for value in range(1, 1001):
        assert chain_answer(log_min(value)) == exact_min(value) % MOD, value
    for value in (184320, 102400, 114688, 143360, 180224, 65536,
                  81920, 73728, 36864, 158208, 7680, 6144):
        assert chain_answer(log_min(value)) == exact_min(value) % MOD, value
    for value in sorted(BRUTE)[:200]:
        assert exact_min(value) == BRUTE[value], value

    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=1500, max_output_bytes=1100)

    suite.sample(SAMPLE)

    suite.add_many("02_tiny", [
        case_text([1]),
        case_text([1, 1, 1, 1]),
        case_text([2]),
        case_text([1, 2]),
        case_text([2, 3, 4, 5, 6]),
    ])

    suite.add_many("03_boundary", [
        case_text([MAX_N - 1]),
        case_text([MAX_N - 2]),
        case_text([10 ** 13]),
        case_text([10 ** 13 - 1]),
        case_text([2 ** 46]),
        case_text([2 ** 46 - 1]),
        case_text([99999999999991]),
        case_text([1, MAX_N - 1]),
        case_text([MAX_N - 1, MAX_N - 2, MAX_N - 3]),
    ])

    suite.add_many("04_structured", [
        case_text(range(1001, 1101)),
        case_text(range(1100, 1000, -1)),
        case_text([98765432101234] * 100),
        case_text([MAX_N - 1000 - index for index in range(100)]),
        case_text([7, 7, 11, 11, 13, 13] * 16 + [17, 17, 17, 17]),
        case_text([2, 3] * 50),
        case_text([MAX_N - 1 - index for index in range(50)] + [index + 1 for index in range(50)]),
    ])

    suite.add_many("05_adversarial", [
        case_text([2 ** power for power in range(1, 47)] +
                  [3 * 2 ** power for power in range(0, 46)] +
                  [5 * 2 ** power for power in range(0, 8)]),
        case_text([963761198400 * multiplier for multiplier in (8, 9, 10)] +
                  [73513440 * multiplier for multiplier in range(4, 51)]),
        case_text([73513440 * multiplier for multiplier in range(1, 51)]),
    ])

    for seed in range(32):
        rng = random.Random(20260000 + seed * 7919)
        values = []
        for _ in range(200):
            draw = rng.random()
            if draw < 0.5:
                values.append(rng.randrange(1, MAX_N))
            elif draw < 0.8:
                values.append(rng.randrange(1, 10 ** 6))
            else:
                values.append(rng.randrange(1, 1000))
        for part in range(2):
            suite.add("06_random", f"s{seed:02d}_{part}",
                      case_text(values[part * 100:(part + 1) * 100]), seed=seed)

    def exhaustive_blocks():
        values = list(range(1, 301))
        for start in range(0, len(values), 100):
            yield f"n{start:03d}", case_text(values[start:start + 100])

    suite.exhaustive_cases(exhaustive_blocks)

    suite.add("08_max_input", "hundred_fourteen_digit",
              case_text([MAX_N - 1 - 2 * index for index in range(100)]))

    suite.add("09_max_output", "hundred_nine_digit",
              case_text(nine_digit_block(9001, low=10 ** 13)))

    suite.add_many("10_format", [
        " 3 \n 1024 \n",
        "3\r\n1024\r\n",
        "3\t 1024\n",
        "\n\n3\n\n1024\n\n",
        case_text([5, 5, 1024, 1024, 5]),
    ])

    suite.add_many("11_state", [
        case_text([963761198400] * 100),
        case_text([123456789, 987654321] * 50),
        case_text([index % 97 + 1 for index in range(100)]),
    ])

    suite.add_many("12_numeric", [
        case_text([MAX_N - 1, MAX_N - 2]),
        case_text([10 ** 13, 10 ** 13 - 1]),
        case_text([2 ** 46, 2 ** 46 - 1]),
        case_text([10 ** power for power in range(1, 14)]),
        case_text([MAX_N - 1, 1]),
    ])

    suite.add("13_long_run", "max_repeated", case_text([MAX_N - 1] * 100))

    suite.add("14_extreme", "combined_maxima",
              case_text(nine_digit_block(14001, low=MAX_N // 10)))

    suite.add("15_envelope", "no_trailing_newline", "3\n1024", raw=True)
    suite.add("15_envelope", "leading_zeros", "0003\n0001024\n", raw=True)
    suite.add("15_envelope", "tabs_everywhere", "3\t1024\n", raw=True)
    suite.add("15_envelope", "carriage_return_no_newline", "3\r\n1024", raw=True)
    suite.add("15_envelope", "trailing_spaces", "3 \n1024 \n", raw=True)
    suite.add("15_envelope", "blank_only_separators", "\n\n\n3\n\n\n1024\n\n\n", raw=True)
    suite.add("15_envelope", "long_zero_token", "0" * 50 + "3\n", raw=True)

    suite.add("18_precision", "near_ties",
              case_text([184320, 102400, 114688, 143360, 180224, 65536,
                         81920, 73728, 36864, 158208, 7680, 6144, 19968,
                         26112, 29184]))

    suite.add("20_heuristic_trap", "balanced_is_wrong", case_text([16, 64]))

    suite.skip("16_recursion",
               "the search depth is the number of factors of N, below 47 for N < 10^14, so the statement bound cannot cause deep recursion")
    suite.skip("17_memory",
               "the only large allocation is a fixed 10 MB sieve of primes up to 10^7, set by the N < 10^14 bound and unchanged by any input")
    suite.skip("19_collision",
               "the program stores divisors in sorted seqs and uses no hash container, so key collisions cannot occur")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
