#!/usr/bin/env python3
import itertools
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

CODE = "PC8F"
CONTEST_MINUTES = 300
MACHINE_COUNT = 3
INF = 10 ** 9
SAMPLE = (
    "4\n"
    "9 25 50 100 150 100 100 150 225 300\n"
    "10 60 120 99 129 15 150 225 135 50 123\n"
    "12 6 60 99 45 135 66 231 63 96 39 50 123\n"
    "15 75 75 75 75 75 75 75 75 75 75 75 75 75 75 75\n"
)


def event_key(time, label):
    return time * 32 + label


def schedule_brute(times, labels):
    count = len(times)
    best = None
    for assignment in itertools.product(range(MACHINE_COUNT + 1), repeat=count):
        groups = [[], [], []]
        solved = 0
        for job, machine in enumerate(assignment):
            if machine < MACHINE_COUNT:
                groups[machine].append(job)
                solved += 1
        events = []
        penalty = 0
        feasible = True
        for machine in range(MACHINE_COUNT):
            load = 0
            for job in sorted(groups[machine], key=lambda j: (times[j], labels[j])):
                load += times[job]
                if load > CONTEST_MINUTES:
                    feasible = False
                events.append((load, labels[job]))
                penalty += load
        if not feasible:
            continue
        events.sort()
        sequence = tuple(label for _, label in events)
        value = (-solved, penalty, sequence)
        if best is None or value < best:
            best = value
    return -best[0], best[1], best[2]


def pareto_states(candidates):
    kept = []
    for state in candidates:
        dominated = False
        for other in candidates:
            if other is state:
                continue
            if (other[0] == state[0] and other[1] <= state[1] and other[2] <= state[2]
                    and (other[1] < state[1] or other[2] < state[2])):
                dominated = True
                break
        if not dominated:
            kept.append(state)
    return set(kept)


def schedule_fast(times, labels):
    problem_count = len(times)
    order = sorted(range(problem_count), key=lambda j: (times[j], labels[j]))

    def can_pack(count):
        loads = [0, 0, 0]

        def descend(position):
            if position == count:
                return True
            job = order[position]
            seen = set()
            for machine in range(MACHINE_COUNT):
                if loads[machine] in seen:
                    continue
                seen.add(loads[machine])
                if loads[machine] + times[job] > CONTEST_MINUTES:
                    continue
                loads[machine] += times[job]
                if descend(position + 1):
                    return True
                loads[machine] -= times[job]
            return False

        return descend(0)

    solved = 0
    for count in range(1, problem_count + 1):
        if can_pack(count):
            solved = count
        else:
            break
    chosen = sorted(order[:solved], key=lambda j: (times[j], labels[j]))
    chosen_times = [times[j] for j in chosen]
    chosen_labels = [labels[j] for j in chosen]

    penalty_by_loads = {(0, 0, 0): 0}
    for position in range(solved):
        next_states = {}
        for loads, penalty in penalty_by_loads.items():
            seen = set()
            for machine in range(MACHINE_COUNT):
                if loads[machine] in seen:
                    continue
                seen.add(loads[machine])
                if loads[machine] + chosen_times[position] > CONTEST_MINUTES:
                    continue
                updated = list(loads)
                updated[machine] += chosen_times[position]
                updated.sort()
                new_penalty = penalty + loads[machine] + chosen_times[position]
                key = tuple(updated)
                if key not in next_states or new_penalty < next_states[key]:
                    next_states[key] = new_penalty
        penalty_by_loads = next_states
    minimum_penalty = min(penalty_by_loads.values())

    def can_finish(remaining, loads, last_key, budget):
        if budget < 0:
            return False
        cache = {}

        def descend(position, machines):
            if position == len(remaining):
                return 0
            key = (position, machines)
            if key in cache:
                return cache[key]
            job = remaining[position]
            duration = chosen_times[job]
            label = chosen_labels[job]
            best = INF
            seen = set()
            for machine in range(MACHINE_COUNT):
                load, started = machines[machine]
                if load + duration > CONTEST_MINUTES:
                    continue
                signature = (load, started)
                if signature in seen:
                    continue
                seen.add(signature)
                if not started and event_key(load + duration, label) <= last_key:
                    continue
                updated = list(machines)
                updated[machine] = (load + duration, 1)
                updated.sort()
                rest = descend(position + 1, tuple(updated))
                if rest < INF:
                    candidate = load + duration + rest
                    if candidate < best:
                        best = candidate
            cache[key] = best
            return best

        initial = tuple(sorted((loads[m], 0) for m in range(MACHINE_COUNT)))
        return descend(0, initial) <= budget

    states = {((0, 0, 0), -1, 0)}
    sequence = []
    for _ in range(solved):
        committed = None
        for job in sorted(range(solved), key=lambda x: chosen_labels[x]):
            if job in sequence:
                continue
            candidates = set()
            for loads, last_key, spent in states:
                for machine in range(MACHINE_COUNT):
                    if machine > 0 and loads[machine] == loads[machine - 1]:
                        continue
                    completion = loads[machine] + chosen_times[job]
                    if completion > CONTEST_MINUTES:
                        continue
                    new_key = event_key(completion, chosen_labels[job])
                    if new_key <= last_key:
                        continue
                    updated = list(loads)
                    updated[machine] = completion
                    updated.sort()
                    updated = tuple(updated)
                    new_spent = spent + completion
                    remaining = tuple(j for j in range(solved)
                                      if j not in sequence and j != job)
                    if can_finish(remaining, updated, new_key, minimum_penalty - new_spent):
                        candidates.add((updated, new_key, new_spent))
            if candidates:
                committed = job
                states = pareto_states(candidates)
                sequence.append(job)
                break
        if committed is None:
            raise RuntimeError("no extension found")
    return solved, minimum_penalty, tuple(chosen_labels[j] for j in sequence)


def solve_dataset(times, use_fast):
    labels = list(range(len(times)))
    if use_fast:
        return schedule_fast(times, labels)
    return schedule_brute(times, labels)


def oracle(text):
    tokens = text.split()
    cursor = 0
    dataset_count = int(tokens[cursor])
    cursor += 1
    lines = []
    for dataset in range(1, dataset_count + 1):
        count = int(tokens[cursor])
        cursor += 1
        times = [int(tokens[cursor + index]) for index in range(count)]
        cursor += count
        solved, penalty, sequence = solve_dataset(times, count > 8)
        line = f"Data set {dataset}:"
        for label in sequence:
            line += " " + chr(65 + label)
        line += f" {solved} {penalty}"
        lines.append(line)
    return "\n".join(lines) + "\n"


def block(datasets):
    return (str(len(datasets)) + "\n"
            + "".join(str(len(dataset)) + " " + " ".join(map(str, dataset)) + "\n"
                      for dataset in datasets))


def random_block(rng, per_seed):
    datasets = []
    items = 0
    while items < per_seed:
        count = rng.randint(5, 15)
        if items + count > per_seed:
            count = per_seed - items
        if count < 5:
            break
        high = rng.choice([10, 60, 150, 300])
        datasets.append([rng.randint(1, high) for _ in range(count)])
        items += count
    return block(datasets)


def exhaustive_blocks():
    yield "five_values_three", block([list(t) for t in itertools.product([1, 2, 3], repeat=5)])
    yield "six_values_two", block([list(t) for t in itertools.product([1, 2], repeat=6)])


def max_input_text():
    return block([[300] * 15 for _ in range(99)])


def max_output_text():
    return block([[60] * 15 for _ in range(99)])


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=6240, max_output_bytes=5040)

    sample_expected = (
        "Data set 1: A B C D E F G H 8 1450\n"
        "Data set 2: E I A J C B F H D 9 1473\n"
        "Data set 3: A J D B K F H I C E L 11 1452\n"
        "Data set 4: A B C D E F G H I J K L 12 2250\n"
    )
    assert oracle(SAMPLE) == sample_expected
    for times in ([1, 1, 1, 1, 1], [300, 300, 300, 1, 1], [5, 5, 10, 10, 20],
                  [60, 60, 300, 3, 4]):
        assert schedule_brute(times, list(range(len(times)))) == \
               schedule_fast(times, list(range(len(times))))

    suite.sample(SAMPLE)

    suite.add("02_tiny", "five_ones", block([[1, 1, 1, 1, 1]]))
    suite.add("02_tiny", "five_distinct", block([[1, 2, 3, 4, 5]]))
    suite.add("02_tiny", "three_fit_two_do_not", block([[300, 300, 300, 1, 1]]))
    suite.add("02_tiny", "two_huge_three_small", block([[1, 1, 1, 300, 300]]))
    suite.add("02_tiny", "minimum_repeated", block([[5] * 5]))

    suite.add("03_boundary", "all_minimum", block([[1] * 15]))
    suite.add("03_boundary", "all_maximum", block([[300] * 15]))
    suite.add("03_boundary", "fourteen_min_one_max", block([[1] * 14 + [300]]))
    suite.add("03_boundary", "all_299", block([[299] * 15]))
    suite.add("03_boundary", "all_twos", block([[2] * 15]))
    suite.add("03_boundary", "one_less_than_max", block([[300, 300, 299, 299, 1]]))

    suite.add("04_structured", "ascending", block([list(range(1, 16))]))
    suite.add("04_structured", "descending", block([list(range(15, 0, -1))]))
    suite.add("04_structured", "all_equal", block([[9] * 15]))
    suite.add("04_structured", "three_clusters",
              block([[5] * 5 + [10] * 5 + [15] * 5]))
    suite.add("04_structured", "alternating", block([[1, 300] * 7 + [150]]))

    suite.add("05_adversarial", "all_sixty", block([[60] * 15]))
    suite.add("05_adversarial", "fibonacci_like",
              block([[1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 100, 120, 140, 160, 180]]))
    suite.add("05_adversarial", "all_sevens", block([[7] * 15]))

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_blocks)

    suite.add("08_max_input", "ninety_nine_full", max_input_text())

    suite.add("09_max_output", "ninety_nine_solvable", max_output_text())

    suite.add("10_format", "extra_spaces", "1\n  5   1 2 3 4 5  \n")
    suite.add("10_format", "tabs", "1\n5\t1\t2\t3\t4\t5\n")
    suite.add("10_format", "carriage_returns", "1\r\n5 1 2 3 4 5\r\n")
    suite.add("10_format", "blank_lines", "\n1\n\n5 1 2 3 4 5\n\n")
    suite.add("10_format", "repeated_cases", "2\n5 1 2 3 4 5\n5 1 2 3 4 5\n")

    suite.add("11_state", "same_block_five_times",
              block([[10, 20, 30, 40, 50]] * 5))
    suite.add("11_state", "mixed_blocks",
              block([[10, 20, 30, 40, 50], [50, 40, 30, 20, 10]] * 3))
    suite.add("11_state", "overlapping", block([[1, 2, 3, 4, 5], [1, 2, 3, 4, 5], [6, 7, 8, 9, 10]]))

    suite.add("12_numeric", "full_sum_nine_hundred", block([[61] + [60] * 13 + [59]]))
    suite.add("12_numeric", "two_huge_and_small",
              block([[300, 300, 300, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]]))
    suite.add("12_numeric", "nine_hundreds", block([[100] * 9]))
    suite.add("12_numeric", "six_half_hundreds", block([[150] * 6]))

    rng = random.Random(777)
    suite.add("13_long_run", "random_sixty_repeated",
              block([[rng.randint(1, 60) for _ in range(15)] for _ in range(99)]))
    suite.add("13_long_run", "random_fifteen_repeated",
              block([[rng.randint(1, 15) for _ in range(15)] for _ in range(99)]))

    extreme = []
    for index in range(99):
        if index % 3 == 0:
            extreme.append([60] * 15)
        elif index % 3 == 1:
            extreme.append([300] * 15)
        else:
            extreme.append([rng.randint(1, 120) for _ in range(15)])
    suite.add("14_extreme", "combined_maxima", block(extreme))

    suite.add("15_envelope", "no_trailing_newline", "1\n5 1 2 3 4 5", raw=True)
    suite.add("15_envelope", "leading_zeros", "1\n5 01 002 0003 00004 5\n", raw=True)
    suite.add("15_envelope", "tab_separated", "1\n5\t10\t20\t30\t40\t50\n", raw=True)
    suite.add("15_envelope", "crlf_bytes", "2\r\n5 1 2 3 4 5\r\n5 5 4 3 2 1\r\n", raw=True)
    suite.add("15_envelope", "trailing_spaces", "1\n5 1 2 3 4 5   \n", raw=True)
    suite.add("15_envelope", "blank_only_separators", "\n\n1\n5 1 2 3 4 5\n\n", raw=True)

    suite.add("17_memory", "largest_repeated_block",
              block([[rng.randint(100, 300) for _ in range(15)] for _ in range(99)]))

    suite.add("20_heuristic_trap", "shortest_first_packing_fails",
              block([[60, 60, 300, 3]]))
    suite.add("20_heuristic_trap", "shortest_first_balance_fails",
              block([[5, 299, 2, 30, 1]]))

    suite.skip("16_recursion",
               "the statement has no recursive structure; every data set is a flat list of times")
    suite.skip("18_precision",
               "all arithmetic is integer minutes and penalties; there are no floating-point values")
    suite.skip("19_collision",
               "the solution keeps loads in fixed arrays and sorts small lists; no hash container is used")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
