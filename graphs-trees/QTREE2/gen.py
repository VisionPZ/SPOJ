#!/usr/bin/env python3
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def oracle(cases):
    case_outputs = []
    for node_count, edges, commands in cases:
        adjacency = [[] for _ in range(node_count + 1)]
        for left_node, right_node, cost in edges:
            adjacency[left_node].append((right_node, cost))
            adjacency[right_node].append((left_node, cost))

        parent = [0] * (node_count + 1)
        depth = [0] * (node_count + 1)
        dist = [0] * (node_count + 1)
        parent[1] = -1
        stack = [1]
        while stack:
            node = stack.pop()
            for neighbor, cost in adjacency[node]:
                if neighbor != parent[node]:
                    parent[neighbor] = node
                    depth[neighbor] = depth[node] + 1
                    dist[neighbor] = dist[node] + cost
                    stack.append(neighbor)

        answers = []
        for command in commands:
            if command[0] == 'DIST':
                _, first_node, second_node = command
                answers.append(str(dist[first_node] + dist[second_node] - 2 * dist[lca(parent, depth, first_node, second_node)]))
            elif command[0] == 'KTH':
                _, first_node, second_node, kth_value = command
                lca_node = lca(parent, depth, first_node, second_node)
                first_to_lca = depth[first_node] - depth[lca_node] + 1
                if kth_value <= first_to_lca:
                    node = first_node
                    steps_up = kth_value - 1
                    while steps_up > 0:
                        node = parent[node]
                        steps_up -= 1
                    answers.append(str(node))
                else:
                    node = second_node
                    second_to_lca = depth[second_node] - depth[lca_node]
                    steps_from_second = second_to_lca - (kth_value - first_to_lca)
                    while steps_from_second > 0:
                        node = parent[node]
                        steps_from_second -= 1
                    answers.append(str(node))
        case_outputs.append('\n'.join(answers))
    return '\n\n'.join(case_outputs) + '\n'


def lca(parent, depth, first_node, second_node):
    while depth[first_node] > depth[second_node]:
        first_node = parent[first_node]
    while depth[second_node] > depth[first_node]:
        second_node = parent[second_node]
    while first_node != second_node:
        first_node = parent[first_node]
        second_node = parent[second_node]
    return first_node


def brute_oracle(cases):
    case_outputs = []
    for node_count, edges, commands in cases:
        adjacency = [[] for _ in range(node_count + 1)]
        for left_node, right_node, cost in edges:
            adjacency[left_node].append((right_node, cost))
            adjacency[right_node].append((left_node, cost))

        answers = []
        for command in commands:
            if command[0] == 'DIST':
                _, first_node, second_node = command
                queue = [(first_node, 0)]
                came_from = {first_node: 0}
                distance = 0
                while queue:
                    node, dist_so_far = queue.pop(0)
                    if node == second_node:
                        distance = dist_so_far
                        break
                    for neighbor, cost in adjacency[node]:
                        if neighbor not in came_from:
                            came_from[neighbor] = node
                            queue.append((neighbor, dist_so_far + cost))
                answers.append(str(distance))
            elif command[0] == 'KTH':
                _, first_node, second_node, kth_value = command
                queue = [first_node]
                came_from = {first_node: None}
                while queue:
                    node = queue.pop(0)
                    if node == second_node:
                        break
                    for neighbor, _ in adjacency[node]:
                        if neighbor not in came_from:
                            came_from[neighbor] = node
                            queue.append(neighbor)
                path = []
                node = second_node
                while node is not None:
                    path.append(node)
                    node = came_from[node]
                path.reverse()
                answers.append(str(path[kth_value - 1]))
        case_outputs.append('\n'.join(answers))
    return '\n\n'.join(case_outputs) + '\n'


def render_input(cases):
    chunks = [str(len(cases)) + '\n']
    for node_count, edges, commands in cases:
        chunks.append('\n')
        chunks.append(str(node_count) + '\n')
        chunks.extend(f'{left} {right} {cost}\n' for left, right, cost in edges)
        for command in commands:
            chunks.append(' '.join(str(part) for part in command) + '\n')
        chunks.append('DONE\n')
    return ''.join(chunks)


def write(name, cases):
    input_text = render_input(cases)
    (ROOT / 'in' / f'{name}.txt').write_text(input_text)
    (ROOT / 'out' / f'{name}.out').write_text(oracle(cases))


def random_tree(node_count, rng, shape):
    edges = []
    for node in range(2, node_count + 1):
        if shape == 'chain':
            parent = node - 1
        elif shape == 'star':
            parent = 1
        elif shape == 'balanced':
            parent = node // 2
        else:
            parent = rng.randint(1, node - 1)
        edges.append((parent, node, rng.randint(1, 100000)))
    return edges


def random_commands(rng, node_count, edge_count, command_count, dist_ratio=0.5, depth=None, parent=None):
    commands = []
    for _ in range(command_count):
        if rng.random() < dist_ratio:
            commands.append(('DIST', rng.randint(1, node_count), rng.randint(1, node_count)))
        else:
            a = rng.randint(1, node_count)
            b = rng.randint(1, node_count)
            if depth is not None and parent is not None:
                path_len = 1
                x, y = a, b
                while depth[x] > depth[y]:
                    x = parent[x]
                    path_len += 1
                while depth[y] > depth[x]:
                    y = parent[y]
                    path_len += 1
                while x != y:
                    x = parent[x]
                    y = parent[y]
                    path_len += 2
                max_k = max(1, path_len)
            else:
                max_k = node_count
            k = rng.randint(1, max_k)
            commands.append(('KTH', a, b, k))
    return commands


SAMPLE_INPUT = [
    (6, [(1, 2, 1), (2, 4, 1), (2, 5, 2), (1, 3, 1), (3, 6, 2)],
     [('DIST', 4, 6), ('KTH', 4, 6, 4)]),
]

assert oracle(SAMPLE_INPUT) == '5\n3\n'
assert render_input(SAMPLE_INPUT) == '1\n\n6\n1 2 1\n2 4 1\n2 5 2\n1 3 1\n3 6 2\nDIST 4 6\nKTH 4 6 4\nDONE\n'

EDGE_CASE_1 = (1, [], [('DIST', 1, 1)])
assert oracle([EDGE_CASE_1]) == '0\n'
assert brute_oracle([EDGE_CASE_1]) == oracle([EDGE_CASE_1])

EDGE_CASE_2 = (2, [(1, 2, 1)], [('DIST', 1, 2), ('DIST', 2, 2), ('KTH', 1, 2, 1), ('KTH', 1, 2, 2)])
assert oracle([EDGE_CASE_2]) == '1\n0\n1\n2\n'
assert brute_oracle([EDGE_CASE_2]) == oracle([EDGE_CASE_2])

EDGE_CASE_3 = (3, [(1, 2, 10), (2, 3, 20)], [('DIST', 1, 3), ('KTH', 1, 3, 1), ('KTH', 1, 3, 2), ('KTH', 1, 3, 3)])
assert oracle([EDGE_CASE_3]) == '30\n1\n2\n3\n'
assert brute_oracle([EDGE_CASE_3]) == oracle([EDGE_CASE_3])

rng = random.Random(20261202)

(ROOT / 'in').mkdir(exist_ok=True)
(ROOT / 'out').mkdir(exist_ok=True)

write('1_sample', SAMPLE_INPUT)

edge_cases = [
    (1, [], [('DIST', 1, 1), ('KTH', 1, 1, 1)]),
    (2, [(1, 2, 5)], [('DIST', 1, 2), ('DIST', 2, 1), ('KTH', 1, 2, 1), ('KTH', 1, 2, 2), ('KTH', 2, 1, 1), ('KTH', 2, 1, 2)]),
    (2, [(1, 2, 0)], [('DIST', 1, 2), ('DIST', 2, 2)]),
    (3, [(1, 2, 3), (1, 3, 4)],
     [('DIST', 2, 3), ('DIST', 2, 2), ('KTH', 2, 3, 1), ('KTH', 2, 3, 2), ('KTH', 2, 3, 3)]),
    (5, [(1, 2, 2), (2, 3, 3), (3, 4, 4), (4, 5, 5)],
     [('DIST', 1, 5), ('DIST', 5, 1), ('KTH', 1, 5, 1), ('KTH', 1, 5, 3), ('KTH', 1, 5, 5), ('KTH', 5, 1, 1)]),
]
assert oracle(edge_cases) == brute_oracle(edge_cases)
write('2_edges', edge_cases)

def build_depth_parent(node_count, edges):
    adjacency = [[] for _ in range(node_count + 1)]
    for left, right, _ in edges:
        adjacency[left].append(right)
        adjacency[right].append(left)
    depth = [0] * (node_count + 1)
    parent = [0] * (node_count + 1)
    stack = [1]
    parent[1] = -1
    while stack:
        node = stack.pop()
        for neighbor in adjacency[node]:
            if neighbor != parent[node]:
                parent[neighbor] = node
                depth[neighbor] = depth[node] + 1
                stack.append(neighbor)
    return depth, parent

wide_cases = []
for shape in ('chain', 'balanced', 'star', 'random'):
    nodes = 10000
    edges = random_tree(nodes, rng, shape)
    depth, parent = build_depth_parent(nodes, edges)
    wide_cases.append((nodes, edges, random_commands(rng, nodes, nodes - 1, 400, depth=depth, parent=parent)))
write('3_wide', wide_cases)

random_cases = []
for _ in range(20):
    node_count = rng.randint(2, 5000)
    shape = rng.choice(['chain', 'star', 'balanced', 'random'])
    edges = random_tree(node_count, rng, shape)
    depth, parent = build_depth_parent(node_count, edges)
    commands = random_commands(rng, node_count, len(edges), 200, depth=depth, parent=parent)
    random_cases.append((node_count, edges, commands))
write('4_random', random_cases)

io_nodes = 10000
io_edges = random_tree(io_nodes, rng, 'star')
io_commands = [('DIST', rng.randint(1, io_nodes), rng.randint(1, io_nodes)) for _ in range(100000)]
write('5_io', [(io_nodes, io_edges, io_commands)])

print('generated five cases, largest output', len(oracle([(io_nodes, io_edges, io_commands)])))