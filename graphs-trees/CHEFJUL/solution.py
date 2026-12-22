import sys


def determinant(matrix):
    size = len(matrix)
    if size == 0:
        return 1
    work = [row[:] for row in matrix]
    sign = 1
    previous = 1
    for pivot_index in range(size - 1):
        if work[pivot_index][pivot_index] == 0:
            swap_row = -1
            for row_index in range(pivot_index + 1, size):
                if work[row_index][pivot_index] != 0:
                    swap_row = row_index
                    break
            if swap_row == -1:
                return 0
            work[pivot_index], work[swap_row] = work[swap_row], work[pivot_index]
            sign = -sign
        pivot = work[pivot_index][pivot_index]
        for row_index in range(pivot_index + 1, size):
            for col_index in range(pivot_index + 1, size):
                work[row_index][col_index] = (
                    work[row_index][col_index] * pivot
                    - work[row_index][pivot_index] * work[pivot_index][col_index]
                ) // previous
        previous = pivot
    return sign * work[size - 1][size - 1]


def count_configurations(island_count, connectivity, favorites):
    parent = list(range(island_count))

    def find(node):
        while parent[node] != node:
            parent[node] = parent[parent[node]]
            node = parent[node]
        return node

    for first, second in favorites:
        root_first = find(first)
        root_second = find(second)
        if root_first == root_second:
            return 0
        parent[root_first] = root_second

    component_index = [0] * island_count
    component_of_root = {}
    for island in range(island_count):
        root = find(island)
        if root not in component_of_root:
            component_of_root[root] = len(component_of_root)
        component_index[island] = component_of_root[root]

    component_count = len(component_of_root)
    if component_count == 1:
        return 1

    laplacian = [[0] * component_count for _ in range(component_count)]
    for first in range(island_count):
        for second in range(first + 1, island_count):
            if connectivity[first][second] or connectivity[second][first]:
                first_component = component_index[first]
                second_component = component_index[second]
                if first_component == second_component:
                    continue
                laplacian[first_component][first_component] += 1
                laplacian[second_component][second_component] += 1
                laplacian[first_component][second_component] -= 1
                laplacian[second_component][first_component] -= 1

    minor = [row[:-1] for row in laplacian[:-1]]
    return determinant(minor)


def main():
    raw = sys.stdin.buffer.read().decode()
    length = len(raw)
    position = 0

    def read_integer():
        nonlocal position
        while position < length and not raw[position].isdigit():
            position += 1
        value = 0
        while position < length and raw[position].isdigit():
            value = value * 10 + (ord(raw[position]) - 48)
            position += 1
        return value

    test_count = read_integer()
    answers = []
    for _ in range(test_count):
        island_count = read_integer()
        connectivity = []
        for _ in range(island_count):
            row = []
            while len(row) < island_count:
                character = raw[position]
                position += 1
                if character == '0' or character == '1':
                    row.append(1 if character == '1' else 0)
            connectivity.append(row)
        favorite_count = read_integer()
        favorites = []
        for _ in range(favorite_count):
            first = read_integer() - 1
            second = read_integer() - 1
            favorites.append((first, second))
        answers.append(str(count_configurations(island_count, connectivity, favorites)))
    sys.stdout.write("\n".join(answers) + "\n")


main()
