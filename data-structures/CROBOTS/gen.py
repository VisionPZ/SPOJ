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

CODE = "CROBOTS"
SAMPLE = """4
5 4
2 2
1 1 E
5 4 W
1 F 7
2 F 7
5 4
2 4
1 1 E
5 4 W
1 F 3
2 F 1
1 L 1
1 F 3
5 4
2 2
1 1 E
5 4 W
1 L 96
1 F 2
5 4
2 3
1 1 E
5 4 W
1 F 4
1 L 1
1 F 20
"""
DIRECTION_VECTORS = {"N": (0, 1), "E": (1, 0), "S": (0, -1), "W": (-1, 0)}
LEFT_OF = {"N": "W", "W": "S", "S": "E", "E": "N"}
RIGHT_OF = {"N": "E", "E": "S", "S": "W", "W": "N"}


def simulate(warehouse_width, warehouse_height, robots, instructions):
    positions = {}
    for robot, (x, y, direction) in enumerate(robots, start=1):
        positions[(x, y)] = robot
    report = ""
    for robot, action, repeat in instructions:
        if report:
            continue
        x, y, direction = robots[robot - 1]
        if action == "L":
            for _ in range(repeat % 4):
                direction = LEFT_OF[direction]
            robots[robot - 1] = (x, y, direction)
        elif action == "R":
            for _ in range(repeat % 4):
                direction = RIGHT_OF[direction]
            robots[robot - 1] = (x, y, direction)
        else:
            dx, dy = DIRECTION_VECTORS[direction]
            for _ in range(repeat):
                new_x, new_y = x + dx, y + dy
                if not (1 <= new_x <= warehouse_width and 1 <= new_y <= warehouse_height):
                    report = f"Robot {robot} crashes into the wall"
                    break
                if (new_x, new_y) in positions:
                    report = f"Robot {robot} crashes into robot {positions[(new_x, new_y)]}"
                    break
                del positions[(x, y)]
                x, y = new_x, new_y
                positions[(x, y)] = robot
            robots[robot - 1] = (x, y, direction)
    return report or "OK"


def oracle(text):
    tokens = text.split()
    index = 0
    test_count = int(tokens[index])
    index += 1
    lines = []
    for _ in range(test_count):
        width = int(tokens[index])
        height = int(tokens[index + 1])
        index += 2
        robot_count = int(tokens[index])
        instruction_count = int(tokens[index + 1])
        index += 2
        robots = []
        for _ in range(robot_count):
            x = int(tokens[index])
            y = int(tokens[index + 1])
            direction = tokens[index + 2]
            index += 3
            robots.append((x, y, direction))
        instructions = []
        for _ in range(instruction_count):
            robot = int(tokens[index])
            action = tokens[index + 1]
            repeat = int(tokens[index + 2])
            index += 3
            instructions.append((robot, action, repeat))
        lines.append(simulate(width, height, robots, instructions))
    return "\n".join(lines) + "\n"


def test_text(warehouse, robots, instructions):
    width, height = warehouse
    parts = [f"{width} {height}", f"{len(robots)} {len(instructions)}"]
    for x, y, direction in robots:
        parts.append(f"{x} {y} {direction}")
    for robot, action, repeat in instructions:
        parts.append(f"{robot} {action} {repeat}")
    return "\n".join(parts) + "\n"


def multi_text(cases):
    return f"{len(cases)}\n" + "".join(cases)


def random_block(rng, per_seed):
    cases = []
    for _ in range(10):
        width = rng.randint(1, 8)
        height = rng.randint(1, 8)
        robot_count = rng.randint(1, min(6, width * height))
        spots = rng.sample([(x, y) for x in range(1, width + 1) for y in range(1, height + 1)], robot_count)
        robots = [(x, y, rng.choice("NESW")) for x, y in spots]
        instructions = [(rng.randint(1, robot_count), rng.choice("LRF"), rng.randint(1, 5))
                        for _ in range(rng.randint(1, 8))]
        cases.append(test_text((width, height), robots, instructions))
    return multi_text(cases)


def exhaustive_inputs():
    cases = []
    for x, y in ((1, 1),):
        for direction in "NESW":
            for action in "LRF":
                cases.append(test_text((1, 2), [(x, y, direction)], [(1, action, 1)]))
    return [("small_space", multi_text(cases))]


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=6500, max_output_bytes=800)

    assert oracle(SAMPLE) == (
        "Robot 1 crashes into the wall\n"
        "Robot 1 crashes into robot 2\n"
        "OK\n"
        "Robot 1 crashes into robot 2\n")
    assert oracle("1\n1 1\n1 1\n1 1 N\n1 F 1\n") == "Robot 1 crashes into the wall\n"
    assert oracle("1\n1 1\n1 1\n1 1 N\n1 L 4\n") == "OK\n"

    suite.sample(SAMPLE)

    suite.add("02_tiny", "single_cell_wall",
              "1\n1 1\n1 1\n1 1 N\n1 F 1\n")
    suite.add("02_tiny", "single_cell_ok",
              "1\n1 1\n1 1\n1 1 N\n1 L 4\n")
    suite.add("02_tiny", "two_robots_adjacent",
              "1\n2 1\n2 1\n1 1 E\n2 1 W\n1 F 1\n")
    suite.add("02_tiny", "turn_only",
              "1\n1 1\n1 1\n1 1 S\n1 R 100\n")

    suite.add("03_boundary", "corner_outward",
              "1\n100 100\n1 1\n1 1 S\n1 F 1\n")
    suite.add("03_boundary", "far_corner",
              "1\n100 100\n1 1\n100 100 N\n1 F 1\n")
    suite.add("03_boundary", "full_walk",
              "1\n100 100\n1 1\n1 1 E\n1 F 99\n")
    suite.add("03_boundary", "full_walk_over",
              "1\n100 100\n1 1\n1 1 N\n1 F 100\n")
    suite.add("03_boundary", "max_robots",
              multi_text([test_text((100, 100),
                                    [(x, y, "N") for x in range(1, 11) for y in range(1, 11)],
                                    [(1, "L", 100)])]))

    suite.add("04_structured", "row_of_robots",
              "1\n10 1\n5 1\n" + "".join(f"{x} 1 E\n" for x in range(1, 6)) +
              "1 F 100\n")
    suite.add("04_structured", "column_of_robots",
              "1\n1 10\n5 1\n" + "".join(f"1 {y} N\n" for y in range(1, 6)) +
              "1 F 100\n")
    suite.add("04_structured", "pinwheel",
              "1\n4 4\n4 4\n1 1 E\n4 1 N\n4 4 W\n1 4 S\n" +
              "".join(f"{r} F 2\n{r} L 1\n" for r in range(1, 5)))
    suite.add("04_structured", "all_turns",
              "1\n3 3\n1 1\n2 2 N\n1 R 1\n1 L 1\n1 R 2\n1 L 3\n")

    suite.add("05_adversarial", "long_walk_wall",
              "1\n100 100\n1 1\n50 50 E\n1 F 100\n")
    suite.add("05_adversarial", "robot_chain",
              "1\n100 1\n100 1\n" + "".join(f"{x} 1 W\n" for x in range(1, 101)) +
              "1 F 100\n")

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_inputs)

    def maximum_case(size):
        return test_text((size, size),
                         [(1 + (i * 7) % size, 1 + (i * 13) % size, "NESW"[i % 4])
                          for i in range(100)],
                         [(r, "FR"[r % 2], 100) for r in range(1, 101)])

    suite.add("08_max_input", "three_maximum_tests",
              multi_text([maximum_case(100), maximum_case(99), maximum_case(97), maximum_case(95)]))

    crash_cases = []
    for offset in range(26):
        width = 5 + offset
        crash_cases.append(test_text((width, 1), [(1, 1, "E"), (width, 1, "W")], [(1, "F", 100)]))
    suite.add("09_max_output", "twenty_six_crashes", multi_text(crash_cases))

    suite.add("10_format", "extra_spaces",
              " 1 \n 5 4 \n 2 2 \n 1 1 E \n 5 4 W \n 1 F 7 \n 2 F 7 \n")
    suite.add("10_format", "tabs",
              "1\n5\t4\n2\t2\n1\t1\tE\n5\t4\tW\n1\tF\t7\n2\tF\t7\n")
    suite.add("10_format", "carriage_returns",
              "1\r\n5 4\r\n2 2\r\n1 1 E\r\n5 4 W\r\n1 F 7\r\n2 F 7\r\n")
    suite.add("10_format", "blank_lines",
              "\n1\n\n5 4\n\n2 2\n1 1 E\n5 4 W\n\n1 F 7\n2 F 7\n")

    suite.add("11_state", "same_twice",
              multi_text([test_text((5, 5), [(1, 1, "E")], [(1, "F", 10)])] * 2))
    suite.add("11_state", "mixed_blocks",
              multi_text([test_text((5, 5), [(1, 1, "E")], [(1, "F", 10)]),
                          test_text((5, 5), [(5, 5, "W")], [(1, "F", 10)]),
                          test_text((5, 5), [(1, 1, "E")], [(1, "F", 10)])]))
    suite.add("11_state", "robot_reuse",
              multi_text([test_text((3, 3), [(1, 1, "E"), (3, 3, "W")],
                                    [(1, "F", 1), (2, "F", 1), (1, "L", 1)])] * 2))

    suite.add("12_numeric", "max_repeat_100",
              "1\n100 100\n1 1\n1 1 E\n1 F 100\n")
    suite.add("12_numeric", "max_turn_repeat",
              "1\n100 100\n1 1\n50 50 N\n1 L 100\n1 R 100\n1 L 99\n")
    suite.add("12_numeric", "all_four_directions",
              "1\n100 100\n4 4\n1 1 E\n100 1 N\n100 100 W\n1 100 S\n" +
              "".join(f"{r} F 100\n{r} R 100\n" for r in range(1, 5)))

    suite.add("13_long_run", "hundred_robots_hundred_instructions",
              multi_text([test_text((100, 100),
                                    [(1 + (i * 7) % 100, 1 + (i * 13) % 100, "NESW"[i % 4]) for i in range(100)],
                                    [(i + 1, "LRF"[i % 3], 100) for i in range(100)])]))

    suite.add("14_extreme", "combined_maxima",
              multi_text([test_text((100, 100),
                                    [(1 + (i * 3) % 100, 1 + (i * 11) % 100, "NESW"[i % 4]) for i in range(100)],
                                    [(i + 1, "F", 100) for i in range(100)]) for _ in range(3)]))

    suite.add("15_envelope", "no_trailing_newline",
              "1\n1 1\n1 1\n1 1 N\n1 L 4", raw=True)
    suite.add("15_envelope", "leading_zeros",
              "0001\n0005 0004\n0002 0002\n0001 0001 E\n0005 0004 W\n0001 F 0007\n0002 F 0007\n")
    suite.add("15_envelope", "one_token_per_line",
              "\n".join("1 5 4 2 2 1 1 E 5 4 W 1 F 7 2 F 7".split("\n")) + "\n")
    suite.add("15_envelope", "crlf_tabs",
              "1\r\n5\t4\r\n2\t2\r\n1\t1\tE\r\n5\t4\tW\r\n1\tF\t7\r\n2\tF\t7\r\n")
    suite.add("15_envelope", "long_zero_token",
              "1\n5 4\n2 2\n0000000001 1 E\n5 4 W\n1 F 7\n2 F 7\n")

    suite.skip("16_recursion",
               "the solution loops over robots and instructions; there is no recursion")
    suite.skip("17_memory",
               "the occupancy grid is at most 102 by 102 integers; no large allocation exists")
    suite.skip("18_precision",
               "all coordinates are small integers; there is no floating point arithmetic")
    suite.skip("19_collision",
               "the occupancy grid is a dense array; no hash container is involved")
    suite.skip("20_heuristic_trap",
               "the simulation follows the instructions exactly; no choice is ever made")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
