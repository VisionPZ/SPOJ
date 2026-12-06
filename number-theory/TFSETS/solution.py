#!/usr/bin/env python3
import sys

MODULUS = 1000000001


def build_row_masks(max_width):
    tables = []
    for width in range(max_width + 1):
        tables.append([mask for mask in range(1 << width) if not (mask & (mask << 1))])
    return tables


ROW_MASKS = build_row_masks(11)


def count_shape(rows):
    if not rows:
        return 1
    states = {0: 1}
    for width in rows:
        allowed = ROW_MASKS[width]
        next_states = {}
        for previous, ways in states.items():
            for current in allowed:
                if previous & current == 0:
                    next_states[current] = next_states.get(current, 0) + ways
        states = next_states
    return sum(states.values())


def main():
    tokens = sys.stdin.buffer.read().split()
    if not tokens:
        return
    case_count = int(tokens[0])
    query_values = [int(token) for token in tokens[1:1 + case_count]]
    max_value = max(query_values)

    core_total = max_value - max_value // 2 - max_value // 3 + max_value // 6
    shape_counts = {(): 1}
    shape_usage = {(): core_total}
    rows_of_core = {}
    pending_values = sorted(set(query_values))
    answers = {}
    next_index = 0

    for value in range(1, max_value + 1):
        core = value
        row = 0
        column = 0
        while core % 2 == 0:
            core //= 2
            row += 1
        while core % 3 == 0:
            core //= 3
            column += 1
        rows = rows_of_core.get(core)
        if rows is None:
            rows = []
            rows_of_core[core] = rows
        old_shape = tuple(rows)
        while len(rows) <= row:
            rows.append(0)
        rows[row] = column + 1
        new_shape = tuple(rows)
        shape_usage[old_shape] -= 1
        if new_shape in shape_usage:
            shape_usage[new_shape] += 1
        else:
            shape_usage[new_shape] = 1
            shape_counts[new_shape] = count_shape(rows)
        if next_index < len(pending_values) and value == pending_values[next_index]:
            product = 1
            for shape, usage in shape_usage.items():
                if usage:
                    product = product * pow(shape_counts[shape], usage, MODULUS) % MODULUS
            answers[value] = product
            next_index += 1

    sys.stdout.write("\n".join(str(answers[value]) for value in query_values) + "\n")


main()
