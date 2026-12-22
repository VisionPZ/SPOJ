#!/usr/bin/env python3
import random
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

CODE = "INVESORT"
ALBUM_COUNT = 10
LETTERS = "abcdefghij"
SAMPLE = ("abcdefghij adcbefghij\n"
          "abcdefghij abcdefghij\n"
          "bcdaefghji beagfcdhji\n"
          "* *\n")
MAX_INPUT_BYTES = 100000
MAX_OUTPUT_BYTES = 10000

_distance_table = None


def distance_table():
    global _distance_table
    if _distance_table is not None:
        return _distance_table
    goal = tuple(range(ALBUM_COUNT))
    distances = {goal: 0}
    frontier = deque([goal])
    segments = [(left, right)
                for left in range(ALBUM_COUNT - 1)
                for right in range(left + 1, ALBUM_COUNT)]
    while frontier:
        state = frontier.popleft()
        step = distances[state]
        for left, right in segments:
            neighbor = (state[:left] + state[left:right + 1][::-1]
                        + state[right + 1:])
            if neighbor not in distances:
                distances[neighbor] = step + 1
                frontier.append(neighbor)
    _distance_table = distances
    return distances


def oracle(text):
    table = distance_table()
    tokens = text.split()
    answers = []
    index = 0
    while index + 1 < len(tokens) and tokens[index] != "*":
        current_order = tokens[index]
        desired_order = tokens[index + 1]
        index += 2
        position = {letter: slot for slot, letter in enumerate(desired_order)}
        permutation = tuple(position[letter] for letter in current_order)
        answers.append(str(table[permutation]))
    return "".join(answer + "\n" for answer in answers)


def perm_line(permutation, desired=LETTERS):
    return "".join(LETTERS[value] for value in permutation) + " " + desired


def case_text(permutations, desired=LETTERS):
    return "\n".join(perm_line(permutation, desired)
                     for permutation in permutations) + "\n* *\n"


def random_block(rng, per_seed):
    permutations = []
    for _ in range(per_seed):
        permutation = list(range(ALBUM_COUNT))
        rng.shuffle(permutation)
        permutations.append(tuple(permutation))
    return case_text(permutations)


def permutations_with_distance(distances, wanted, limit=None):
    found = []
    for permutation, value in distances.items():
        if value == wanted:
            found.append(permutation)
            if limit is not None and len(found) >= limit:
                break
    return found


def greedy_steps(permutation):
    order = list(permutation)
    steps = 0
    for slot in range(ALBUM_COUNT):
        if order[slot] == slot:
            continue
        target = order.index(slot, slot)
        order[slot:target + 1] = order[slot:target + 1][::-1]
        steps += 1
    return steps


def lines_to_bytes(permutations, target_bytes):
    lines = []
    total = len("* *\n")
    for permutation in permutations:
        line = perm_line(permutation)
        if total + len(line) + 1 > target_bytes:
            break
        lines.append(line + "\n")
        total += len(line) + 1
    return "".join(lines) + "* *\n"


def main():
    table = distance_table()
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=MAX_INPUT_BYTES,
                  max_output_bytes=MAX_OUTPUT_BYTES)

    identity = tuple(range(ALBUM_COUNT))
    assert oracle(SAMPLE) == "1\n0\n2\n"
    assert table[identity] == 0
    assert table[(1, 0, 2, 3, 4, 5, 6, 7, 8, 9)] == 1
    assert max(table.values()) == 9

    hardest = permutations_with_distance(table, 8, limit=200)
    extreme = permutations_with_distance(table, 9)
    easy_swap = permutations_with_distance(table, 1, limit=50)
    reverse_order = tuple(range(ALBUM_COUNT - 1, -1, -1))
    assert table[reverse_order] == 1

    suite.sample(SAMPLE)

    suite.add("02_tiny", "terminator_only", "* *\n")
    suite.add("02_tiny", "single_identity", case_text([identity]))
    suite.add("02_tiny", "single_swap", case_text([(1, 0, 2, 3, 4, 5, 6, 7, 8, 9)]))
    suite.add("02_tiny", "two_cases", case_text([identity, reverse_order]))

    suite.add("03_boundary", "hardest", case_text(extreme))
    suite.add("03_boundary", "reverse", case_text([reverse_order]))
    suite.add("03_boundary", "rotation_left", case_text([tuple(range(1, ALBUM_COUNT)) + (0,)]))
    suite.add("03_boundary", "rotation_right", case_text([(ALBUM_COUNT - 1,) + tuple(range(ALBUM_COUNT - 1))]))
    suite.add("03_boundary", "identity_then_hardest", case_text([identity] + hardest[:2]))

    suite.add("04_structured", "sorted_pairs", case_text([reverse_order, identity]))
    swap_orders = []
    for slot in range(ALBUM_COUNT - 1):
        order = list(range(ALBUM_COUNT))
        order[slot], order[slot + 1] = order[slot + 1], order[slot]
        swap_orders.append(tuple(order))
    suite.add("04_structured", "adjacent_swaps", case_text(swap_orders))
    suite.add("04_structured", "all_equal_shape", case_text([(5, 6, 7, 8, 9, 0, 1, 2, 3, 4)] * 3))
    suite.add("04_structured", "alternating", case_text([(0, 9, 1, 8, 2, 7, 3, 6, 4, 5), (9, 0, 8, 1, 7, 2, 6, 3, 5, 4)]))
    suite.add("04_structured", "clustered", case_text([(0, 1, 2, 3, 4, 9, 8, 7, 6, 5), (5, 6, 7, 8, 9, 4, 3, 2, 1, 0)]))

    suite.add("05_adversarial", "hardest_block", case_text(hardest[1:4]))
    suite.add("05_adversarial", "hardest_mixed", case_text(hardest[4:8] + easy_swap[:2] + [identity]))
    suite.add("05_adversarial", "hardest_desired_random",
              "".join(perm_line(permutation, "".join(LETTERS[v] for v in desired)) + "\n"
                      for permutation, desired in zip(hardest[8:14], [tuple(range(ALBUM_COUNT - 1, -1, -1))] * 6)) + "* *\n")

    suite.random_cases(random_block, seeds=32, per_seed=200)

    ball = [permutation for permutation, value in table.items() if value <= 2]
    suite.add("07_exhaustive", "ball_radius_two", case_text(ball))

    all_perms = list(table.keys())
    suite.add("08_max_input", "full_byte_budget", lines_to_bytes(all_perms, MAX_INPUT_BYTES))
    suite.add("09_max_output", "output_budget", lines_to_bytes(all_perms[5000:], MAX_INPUT_BYTES))

    suite.add("10_format", "extra_spaces",
              " abcdefghij  adcbefghij \n abcdefghij   abcdefghij \n * * \n")
    suite.add("10_format", "tabs",
              "abcdefghij\tadcbefghij\nabcdefghij\tabcdefghij\n*\t*\n")
    suite.add("10_format", "blank_lines",
              "\nabcdefghij adcbefghij\n\nabcdefghij abcdefghij\n\n* *\n\n")
    suite.add("10_format", "repeated_cases",
              case_text([hardest[0], hardest[0], hardest[0]]))

    suite.add("11_state", "same_twice", case_text([hardest[1], hardest[1]]))
    suite.add("11_state", "mixed_blocks",
              case_text([hardest[1], identity, hardest[1], identity, hardest[1]]))
    suite.add("11_state", "repeat_many", case_text([hardest[2]] * 10))

    suite.add("12_numeric", "max_distance", case_text(extreme + hardest[:8]))
    suite.add("12_numeric", "min_distance", case_text([identity] * 10))
    suite.add("12_numeric", "distance_ladder",
              case_text([permutations_with_distance(table, value, limit=1)[0]
                         for value in range(ALBUM_COUNT)]))

    suite.add("13_long_run", "triple_max_input",
              lines_to_bytes(list(reversed(all_perms)), MAX_INPUT_BYTES * 3))
    suite.add("13_long_run", "hardest_repeated", case_text(hardest * 5))

    suite.add("14_extreme", "combined_maxima",
              lines_to_bytes(hardest * 100, MAX_INPUT_BYTES))

    suite.add("15_envelope", "no_trailing_newline",
              "abcdefghij adcbefghij\n* *", raw=True)
    suite.add("15_envelope", "carriage_returns",
              "abcdefghij adcbefghij\r\nabcdefghij abcdefghij\r\n* *\r\n")
    suite.add("15_envelope", "leading_trailing_spaces",
              "   abcdefghij adcbefghij   \n\t*\t*\t\n")
    suite.add("15_envelope", "no_space_after_asterisk",
              "abcdefghij adcbefghij\n* *")
    suite.add("15_envelope", "blank_only_separators",
              "\n\nabcdefghij adcbefghij\n\n\n* *\n\n")

    suite.add("17_memory", "largest_table",
              lines_to_bytes(all_perms[1000:], MAX_INPUT_BYTES))

    trap = None
    for permutation in all_perms:
        if greedy_steps(permutation) > table[permutation]:
            trap = permutation
            break
    assert trap is not None
    suite.add("20_heuristic_trap", "greedy_fails", case_text([trap, identity]))

    suite.skip("16_recursion",
               "the solution is an iterative breadth-first search with an explicit queue; there is no recursion")
    suite.skip("18_precision",
               "every value is a small integer album index; the program never uses floating point")
    suite.skip("19_collision",
               "the distance table is a flat array indexed by a factorial rank; no hash container is involved")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
