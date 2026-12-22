import collections
import random
import string
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

SOURCE_NAME = "ronnys_work"
SINK_NAME = "ronnys_house"
FNV_OFFSET = 14695981039346656037
FNV_PRIME = 1099511628211
FNV_MASK_64 = (1 << 64) - 1
HASH_MOD = 1024
MAX_INPUT_BYTES = 7_100_000
MAX_OUTPUT_BYTES = 211


class DisjointSet:
    def __init__(self, count):
        self.parent = list(range(count + 1))
        self.rank = [0] * (count + 1)

    def find(self, node):
        root = node
        while self.parent[root] != root:
            root = self.parent[root]
        while self.parent[node] != root:
            nxt = self.parent[node]
            self.parent[node] = root
            node = nxt
        return root

    def union(self, left, right):
        root_a = self.find(left)
        root_b = self.find(right)
        if root_a == root_b:
            return
        if self.rank[root_a] < self.rank[root_b]:
            root_a, root_b = root_b, root_a
        self.parent[root_b] = root_a
        if self.rank[root_a] == self.rank[root_b]:
            self.rank[root_a] += 1


def city_max_flow_push_relabel(inter_count, avenues):
    if inter_count <= 1:
        return None
    if not avenues:
        return 0
    directed_edges = []
    for start_i, end_i, cap in avenues:
        if start_i == end_i or cap <= 0:
            continue
        directed_edges.append((start_i - 1, end_i - 1, cap))
        directed_edges.append((end_i - 1, start_i - 1, cap))
    if not directed_edges:
        return 0
    return push_relabel_max_flow(inter_count, 0, inter_count - 1, directed_edges)


def push_relabel_max_flow(node_count, source, sink, edges):
    cap = [[0] * node_count for _ in range(node_count)]
    adj = [set() for _ in range(node_count)]
    for u_node, v_node, weight in edges:
        if u_node == v_node or weight <= 0:
            continue
        cap[u_node][v_node] += weight
        adj[u_node].add(v_node)
        adj[v_node].add(u_node)

    adj_list = [list(items) for items in adj]
    height = [0] * node_count
    excess = [0] * node_count
    height[source] = node_count
    in_queue = [False] * node_count
    queue = collections.deque()

    for v_node in adj_list[source]:
        initial = cap[source][v_node]
        if initial > 0:
            cap[source][v_node] -= initial
            cap[v_node][source] += initial
            excess[v_node] += initial
            excess[source] -= initial
            if v_node != source and v_node != sink and not in_queue[v_node]:
                in_queue[v_node] = True
                queue.append(v_node)

    while queue:
        u_node = queue.popleft()
        in_queue[u_node] = False
        while excess[u_node] > 0:
            pushed_any = False
            min_height = 10**9
            for v_node in adj_list[u_node]:
                avail = cap[u_node][v_node]
                if avail <= 0:
                    continue
                if height[u_node] == height[v_node] + 1:
                    delta = excess[u_node] if excess[u_node] < avail else avail
                    cap[u_node][v_node] -= delta
                    cap[v_node][u_node] += delta
                    excess[u_node] -= delta
                    excess[v_node] += delta
                    pushed_any = True
                    if v_node != source and v_node != sink and not in_queue[v_node]:
                        in_queue[v_node] = True
                        queue.append(v_node)
                    if excess[u_node] == 0:
                        break
                elif height[v_node] < min_height:
                    min_height = height[v_node]
            if not pushed_any:
                if min_height == 10**9:
                    break
                height[u_node] = min_height + 1

    return excess[sink]


def edmonds_karp_check(node_count, source, sink, edges):
    cap = [[0] * node_count for _ in range(node_count)]
    adj = [set() for _ in range(node_count)]
    for u_node, v_node, weight in edges:
        if u_node == v_node or weight <= 0:
            continue
        cap[u_node][v_node] += weight
        adj[u_node].add(v_node)
        adj[v_node].add(u_node)
    adj_list = [list(items) for items in adj]
    flow = 0
    while True:
        parent = [-1] * node_count
        parent[source] = source
        queue = collections.deque([source])
        while queue and parent[sink] == -1:
            u_node = queue.popleft()
            for v_node in adj_list[u_node]:
                if parent[v_node] == -1 and cap[u_node][v_node] > 0:
                    parent[v_node] = u_node
                    queue.append(v_node)
        if parent[sink] == -1:
            break
        aug = 10**18
        cur = sink
        while cur != source:
            prv = parent[cur]
            if cap[prv][cur] < aug:
                aug = cap[prv][cur]
            cur = prv
        cur = sink
        while cur != source:
            prv = parent[cur]
            cap[prv][cur] -= aug
            cap[cur][prv] += aug
            cur = prv
        flow += aug
    return flow


def oracle(text):
    tokens = text.split()
    pos = 0
    scenario_count = int(tokens[pos])
    pos += 1
    out_lines = []
    for scenario_idx in range(1, scenario_count + 1):
        city_count = int(tokens[pos])
        road_count = int(tokens[pos + 1])
        pos += 2
        name_to_id = {SOURCE_NAME: 0, SINK_NAME: 1}
        city_caps = {}
        for idx in range(city_count):
            city_id = idx + 2
            city_name = tokens[pos]
            inter_count = int(tokens[pos + 1])
            ave_count = int(tokens[pos + 2])
            pos += 3
            name_to_id[city_name] = city_id
            avenues = []
            for _ in range(ave_count):
                from_i = int(tokens[pos])
                to_i = int(tokens[pos + 1])
                cap_i = int(tokens[pos + 2])
                pos += 3
                avenues.append((from_i, to_i, cap_i))
            city_caps[city_id] = city_max_flow_push_relabel(inter_count, avenues)

        total_nodes = 2 * city_count + 2
        flow_edges = []
        total_road_cap = 0
        for _ in range(road_count):
            src_name = tokens[pos]
            dst_name = tokens[pos + 1]
            road_cap = int(tokens[pos + 2])
            pos += 3
            src_id = name_to_id[src_name]
            dst_id = name_to_id[dst_name]
            if src_id != dst_id and road_cap > 0:
                total_road_cap += road_cap
                src_out = src_id if src_id <= 1 else (src_id - 1) * 2 + 1
                dst_in = dst_id if dst_id <= 1 else (dst_id - 1) * 2
                flow_edges.append((src_out, dst_in, road_cap))

        for idx in range(city_count):
            city_id = idx + 2
            width = city_caps[city_id]
            split_cap = total_road_cap if width is None else width
            if split_cap > 0:
                flow_edges.append(((city_id - 1) * 2, (city_id - 1) * 2 + 1, split_cap))

        answer = push_relabel_max_flow(total_nodes, 0, 1, flow_edges) if total_road_cap > 0 else 0
        out_lines.append(f"Scenario #{scenario_idx}: {answer}")
    return "\n".join(out_lines) + "\n"


def format_scenario(cities, roads):
    lines = [f"{len(cities)} {len(roads)}"]
    for name, inter_count, avenues in cities:
        lines.append(f"{name} {inter_count} {len(avenues)}")
        for from_i, to_i, cap_i in avenues:
            lines.append(f"{from_i} {to_i} {cap_i}")
    for src, dst, cap_i in roads:
        lines.append(f"{src} {dst} {cap_i}")
    return "\n".join(lines)


def format_input(scenarios):
    return "\n".join([str(len(scenarios))] + scenarios) + "\n"


def name_of(index, length=20, prefix=""):
    letters = string.ascii_lowercase
    val = index
    chars = []
    target_len = max(1, length - len(prefix))
    for _ in range(target_len):
        chars.append(letters[val % 26])
        val //= 26
    return prefix + "".join(reversed(chars))


def fnv1a_64(word):
    val = FNV_OFFSET
    for ch in word:
        val ^= ord(ch)
        val = (val * FNV_PRIME) & FNV_MASK_64
    return val


def generate_colliding_names(count, target_bucket=0):
    names = []
    candidate = 0
    while len(names) < count:
        word = name_of(candidate, length=20, prefix="collision")
        candidate += 1
        if (fnv1a_64(word) & (HASH_MOD - 1)) == target_bucket:
            names.append(word)
    return names


def complete_city_avenues(inter_count, cap_fn):
    avenues = []
    for left in range(1, inter_count + 1):
        for right in range(left + 1, inter_count + 1):
            avenues.append((left, right, cap_fn(left, right)))
    return avenues


def complete_dag_roads(city_names, cap_fn):
    nodes = [SOURCE_NAME] + city_names + [SINK_NAME]
    roads = []
    for left in range(len(nodes)):
        for right in range(left + 1, len(nodes)):
            roads.append((nodes[left], nodes[right], cap_fn(left, right)))
    return roads


def make_random_scenario(rng, city_count):
    names = []
    used = {SOURCE_NAME, SINK_NAME}
    for idx in range(city_count):
        length = rng.randint(1, 20)
        while True:
            word = name_of(idx + rng.randint(0, 500000), length=length)
            if word not in used:
                used.add(word)
                names.append(word)
                break

    mode = rng.randint(0, 4)
    cities = []
    for city_name in names:
        if mode == 0 and rng.random() < 0.25:
            inter_count = 1
        else:
            inter_count = rng.randint(1, 12 if city_count <= 25 else 8)
        if inter_count == 1:
            ave_count = rng.randint(0, 3)
            avenues = [(1, 1, rng.randint(1, 10000)) for _ in range(ave_count)]
        else:
            ave_count = rng.randint(0, min(40, inter_count * inter_count))
            avenues = []
            if rng.random() < 0.8:
                order = list(range(1, inter_count + 1))
                mid = order[1:-1]
                rng.shuffle(mid)
                path = [1] + mid[: rng.randint(0, len(mid))] + [inter_count]
                for step in range(len(path) - 1):
                    cap_val = rng.randint(1, 10000) if mode != 1 else rng.randint(1, 5)
                    avenues.append((path[step], path[step + 1], cap_val))
            while len(avenues) < ave_count:
                from_i = rng.randint(1, inter_count)
                to_i = rng.randint(1, inter_count)
                cap_val = rng.randint(1, 10000) if mode != 1 else rng.randint(1, 5)
                avenues.append((from_i, to_i, cap_val))
        cities.append((city_name, inter_count, avenues))

    nodes = [SOURCE_NAME] + names + [SINK_NAME]
    roads = []
    max_pairs = len(nodes) * (len(nodes) - 1) // 2
    target_roads = rng.randint(1, min(max_pairs, city_count * 4))
    guaranteed_mid = rng.sample(names, k=min(len(names), rng.randint(0, min(4, len(names)))))
    chain = [SOURCE_NAME] + guaranteed_mid + [SINK_NAME]
    for step in range(len(chain) - 1):
        cap_val = rng.randint(1, 10000) if mode != 1 else rng.randint(1, 5)
        roads.append((chain[step], chain[step + 1], cap_val))
    for _ in range(target_roads):
        left = rng.randint(0, len(nodes) - 2)
        right = rng.randint(left + 1, len(nodes) - 1)
        if mode != 2 and rng.random() < 0.15:
            pass
        cap_val = rng.randint(1, 10000) if mode != 1 else rng.randint(1, 5)
        roads.append((nodes[left], nodes[right], cap_val))
    rng.shuffle(cities)
    rng.shuffle(roads)
    return format_scenario(cities, roads)


def verify_oracle_constants():
    sample_text = (
        "2\n"
        "2 4\n"
        "caracas 4 4\n"
        "1 2 2\n"
        "1 3 2\n"
        "2 3 2\n"
        "2 4 1\n"
        "valencia 4 5\n"
        "1 2 2\n"
        "1 3 3\n"
        "1 4 5\n"
        "2 4 1\n"
        "3 4 1\n"
        "ronnys_work caracas 4\n"
        "ronnys_work valencia 5\n"
        "caracas ronnys_house 2\n"
        "valencia ronnys_house 3\n"
        "4 7\n"
        "caracas 4 4\n"
        "1 2 2\n"
        "1 3 2\n"
        "2 3 2\n"
        "2 4 1\n"
        "valencia 4 4\n"
        "1 2 2\n"
        "1 3 3\n"
        "1 4 5\n"
        "3 4 1\n"
        "maracay 3 2\n"
        "1 2 2\n"
        "2 3 2\n"
        "maracaibo 5 6\n"
        "1 3 5\n"
        "1 4 2\n"
        "2 3 4\n"
        "2 4 4\n"
        "2 5 3\n"
        "4 5 4\n"
        "ronnys_work caracas 4\n"
        "ronnys_work maracaibo 5\n"
        "ronnys_work maracay 3\n"
        "caracas valencia 2\n"
        "maracay valencia 3\n"
        "valencia ronnys_house 4\n"
        "maracaibo ronnys_house 3\n"
    )
    assert oracle(sample_text) == "Scenario #1: 4\nScenario #2: 6\n"
    assert city_max_flow_push_relabel(1, []) is None
    assert city_max_flow_push_relabel(4, [(1, 2, 10), (2, 4, 3), (1, 3, 5), (3, 4, 5)]) == 8
    assert city_max_flow_push_relabel(2, [(1, 2, 3), (1, 2, 4)]) == 7
    diamond_edges = [(0, 2, 10), (0, 3, 10), (2, 3, 10), (2, 1, 10), (3, 1, 10)]
    assert push_relabel_max_flow(4, 0, 1, diamond_edges) == 20
    assert edmonds_karp_check(4, 0, 1, diamond_edges) == 20
    reversal_edges = [(0, 2, 10), (0, 3, 10), (2, 3, 1), (2, 1, 10), (3, 1, 10)]
    assert push_relabel_max_flow(4, 0, 1, reversal_edges) == edmonds_karp_check(4, 0, 1, reversal_edges)
    return sample_text


def build_suite():
    sample_text = verify_oracle_constants()
    suite = Suite(
        "CDC12_A",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )
    suite.sample(sample_text)

    suite.add(
        "02_tiny",
        "single_intersection",
        format_input([
            format_scenario(
                [("a", 1, [])],
                [(SOURCE_NAME, "a", 7), ("a", SINK_NAME, 5)],
            )
        ]),
    )
    suite.add(
        "02_tiny",
        "single_edge_city",
        format_input([
            format_scenario(
                [("z", 2, [(1, 2, 4)])],
                [(SOURCE_NAME, "z", 9), ("z", SINK_NAME, 6)],
            )
        ]),
    )
    suite.add(
        "02_tiny",
        "disconnected_city_direct_road",
        format_input([
            format_scenario(
                [("iso", 2, [])],
                [(SOURCE_NAME, "iso", 10), ("iso", SINK_NAME, 10), (SOURCE_NAME, SINK_NAME, 3)],
            )
        ]),
    )
    suite.add(
        "02_tiny",
        "two_city_diamond",
        format_input([
            format_scenario(
                [("left", 2, [(1, 2, 5)]), ("right", 2, [(1, 2, 4)])],
                [
                    (SOURCE_NAME, "left", 10),
                    (SOURCE_NAME, "right", 10),
                    ("left", "right", 3),
                    ("left", SINK_NAME, 2),
                    ("right", SINK_NAME, 6),
                ],
            )
        ]),
    )

    suite.add(
        "03_boundary",
        "name_lengths_1_and_20",
        format_input([
            format_scenario(
                [
                    ("a", 2, [(1, 2, 1)]),
                    ("z" * 20, 30, [(i, i + 1, 10000) for i in range(1, 30)]),
                ],
                [
                    (SOURCE_NAME, "a", 1),
                    ("a", SINK_NAME, 1),
                    (SOURCE_NAME, "z" * 20, 10000),
                    ("z" * 20, SINK_NAME, 10000),
                ],
            )
        ]),
    )
    suite.add(
        "03_boundary",
        "parallel_avenues_self_loops",
        format_input([
            format_scenario(
                [
                    (
                        "hub",
                        5,
                        [
                            (1, 1, 10000),
                            (1, 2, 100),
                            (1, 2, 9000),
                            (2, 2, 1),
                            (2, 5, 50),
                            (2, 5, 8000),
                            (5, 5, 9999),
                        ],
                    )
                ],
                [(SOURCE_NAME, "hub", 10000), ("hub", SINK_NAME, 10000)],
            )
        ]),
    )
    suite.add(
        "03_boundary",
        "parallel_roads_same_pair",
        format_input([
            format_scenario(
                [("m", 1, [])],
                [(SOURCE_NAME, "m", 10000)] * 20
                + [("m", SINK_NAME, 10000)] * 15
                + [(SOURCE_NAME, SINK_NAME, 10000)] * 10,
            )
        ]),
    )
    suite.add(
        "03_boundary",
        "max_t_min_caps",
        format_input([
            format_scenario(
                [("c", 30, [(i, i + 1, 1) for i in range(1, 30)])],
                [(SOURCE_NAME, "c", 1), ("c", SINK_NAME, 1)],
            )
            for _ in range(10)
        ]),
    )

    chain_names = [name_of(i, length=6, prefix="ch") for i in range(100)]
    chain_cities = []
    for idx, cname in enumerate(chain_names):
        cap_val = 42 if idx == 50 else 10000
        chain_cities.append((cname, 4, [(1, 2, 10000), (2, 3, cap_val), (3, 4, 10000)]))
    chain_roads = [(SOURCE_NAME, chain_names[0], 10000)]
    for idx in range(99):
        chain_roads.append((chain_names[idx], chain_names[idx + 1], 10000))
    chain_roads.append((chain_names[99], SINK_NAME, 10000))
    suite.add("04_structured", "chain_100_bottleneck_mid", format_input([format_scenario(chain_cities, chain_roads)]))

    star_names = [name_of(i, length=6, prefix="st") for i in range(100)]
    star_cities = [(cname, 3, [(1, 2, i + 1), (2, 3, 10000 - i)]) for i, cname in enumerate(star_names)]
    star_roads = []
    for cname in star_names:
        star_roads.append((SOURCE_NAME, cname, 10000))
        star_roads.append((cname, SINK_NAME, 10000))
    suite.add("04_structured", "star_100_parallel", format_input([format_scenario(star_cities, star_roads)]))

    layer_names = [name_of(i, length=6, prefix="ly") for i in range(100)]
    layer_cities = [(cname, 5, [(1, 2, 300), (2, 3, 300), (3, 4, 300), (4, 5, 300)]) for cname in layer_names]
    layer_roads = []
    for i in range(25):
        layer_roads.append((SOURCE_NAME, layer_names[i], 500))
        layer_roads.append((layer_names[75 + i], SINK_NAME, 500))
    for layer in range(3):
        for i in range(25):
            for j in range(0, 25, 5):
                layer_roads.append((layer_names[layer * 25 + i], layer_names[(layer + 1) * 25 + (i + j) % 25], 200))
    suite.add("04_structured", "layered_4x25", format_input([format_scenario(layer_cities, layer_roads)]))

    k30_aves = complete_city_avenues(30, lambda u, v: (u * 37 + v * 53) % 10000 + 1)
    suite.add(
        "04_structured",
        "city_shapes_mix",
        format_input([
            format_scenario(
                [
                    ("complete", 30, k30_aves),
                    ("cycle", 30, [(i, i % 30 + 1, 100 + i) for i in range(1, 31)]),
                    ("path", 30, [(i, i + 1, 5000 - i * 100) for i in range(1, 30)]),
                    ("alleq", 10, [(i, i + 1, 777) for i in range(1, 10)]),
                ],
                [
                    (SOURCE_NAME, "complete", 10000),
                    (SOURCE_NAME, "cycle", 10000),
                    (SOURCE_NAME, "path", 10000),
                    (SOURCE_NAME, "alleq", 10000),
                    ("complete", SINK_NAME, 10000),
                    ("cycle", SINK_NAME, 10000),
                    ("path", SINK_NAME, 10000),
                    ("alleq", SINK_NAME, 10000),
                ],
            )
        ]),
    )

    parallel_city_aves = []
    for mid in range(2, 29):
        parallel_city_aves.append((1, mid, 10))
        parallel_city_aves.append((mid, 30, 10))
    parallel_city_aves.append((1, 29, 15))
    parallel_city_aves.append((29, 30, 15))
    suite.add(
        "05_adversarial",
        "widest_vs_maxflow_city",
        format_input([
            format_scenario(
                [("trapcity", 30, parallel_city_aves)],
                [(SOURCE_NAME, "trapcity", 10000), ("trapcity", SINK_NAME, 10000)],
            )
        ]),
    )

    suite.add(
        "05_adversarial",
        "flow_reversal_dag",
        format_input([
            format_scenario(
                [
                    ("a", 1, []),
                    ("b", 1, []),
                    ("c", 1, []),
                    ("d", 1, []),
                ],
                [
                    (SOURCE_NAME, "a", 10),
                    (SOURCE_NAME, "b", 10),
                    ("a", "c", 10),
                    ("b", "d", 10),
                    ("a", "d", 10),
                    ("c", SINK_NAME, 10),
                    ("d", SINK_NAME, 10),
                ],
            )
        ]),
    )

    suite.add(
        "05_adversarial",
        "prefix_names_near_special",
        format_input([
            format_scenario(
                [
                    ("ronny", 2, [(1, 2, 10)]),
                    ("ronnys_wor", 2, [(1, 2, 20)]),
                    ("ronnys_workx", 2, [(1, 2, 30)]),
                    ("ronnys_hous", 2, [(1, 2, 40)]),
                    ("ronnys_housex", 2, [(1, 2, 50)]),
                ],
                [
                    (SOURCE_NAME, "ronny", 100),
                    ("ronny", "ronnys_wor", 100),
                    ("ronnys_wor", "ronnys_workx", 100),
                    ("ronnys_workx", "ronnys_hous", 100),
                    ("ronnys_hous", "ronnys_housex", 100),
                    ("ronnys_housex", SINK_NAME, 100),
                ],
            )
        ]),
    )

    suite.add(
        "05_adversarial",
        "reverse_order_with_dead_ends",
        format_input([
            format_scenario(
                [
                    ("deadone", 5, [(1, 2, 100), (2, 3, 100)]),
                    ("deadtwo", 1, []),
                    ("last", 2, [(1, 2, 500)]),
                    ("first", 2, [(1, 2, 400)]),
                ],
                [
                    ("last", SINK_NAME, 600),
                    ("first", "last", 450),
                    (SOURCE_NAME, "deadone", 999),
                    ("deadone", "deadtwo", 999),
                    (SOURCE_NAME, "first", 700),
                ],
            )
        ]),
    )

    suite.add(
        "05_adversarial",
        "vertex_split_shared_bottleneck",
        format_input([
            format_scenario(
                [
                    ("mid", 2, [(1, 2, 7)]),
                    ("top", 2, [(1, 2, 10)]),
                    ("bot", 2, [(1, 2, 10)]),
                ],
                [
                    (SOURCE_NAME, "top", 10),
                    (SOURCE_NAME, "bot", 10),
                    ("top", "mid", 10),
                    ("bot", "mid", 10),
                    ("mid", SINK_NAME, 10),
                    ("top", SINK_NAME, 4),
                    ("bot", SINK_NAME, 4),
                ],
            )
        ]),
    )

    rev_widen_aves = [(i, i + 1, 10000 - i * 100) for i in range(1, 30)]
    rev_widen_aves += [(1, 15, 50), (15, 30, 50), (1, 10, 6000), (10, 20, 6000), (20, 30, 6000)]
    rev_widen_aves.reverse()
    suite.add(
        "05_adversarial",
        "reverse_widest_relax",
        format_input([
            format_scenario(
                [("revcity", 30, rev_widen_aves)],
                [(SOURCE_NAME, "revcity", 10000), ("revcity", SINK_NAME, 10000)],
            )
        ]),
    )

    def make_random_block(rng, per_seed):
        scenario_count = 10
        cities_per = max(2, per_seed // scenario_count)
        return format_input([make_random_scenario(rng, cities_per) for _ in range(scenario_count)])

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        items = []
        for mask in range(1, 8):
            avenues = []
            if mask & 1:
                avenues.append((1, 2, 3))
            if mask & 2:
                avenues.append((2, 3, 2))
            if mask & 4:
                avenues.append((1, 3, 1))
            items.append((
                f"k3_mask{mask}",
                format_input([
                    format_scenario(
                        [("c", 3, avenues)],
                        [(SOURCE_NAME, "c", 10), ("c", SINK_NAME, 10), (SOURCE_NAME, SINK_NAME, 1)],
                    )
                ]),
            ))
        return items

    suite.exhaustive_cases(make_exhaustive)

    max_names = [name_of(i, length=20) for i in range(100)]
    max_avenues = complete_city_avenues(30, lambda u, v: 10000)
    max_cities = [(cname, 30, max_avenues) for cname in max_names]
    max_roads = complete_dag_roads(max_names, lambda u, v: 10000)
    max_scenario = format_scenario(max_cities, max_roads)
    suite.add("08_max_input", "full_10x100_k30_dag", format_input([max_scenario] * 10))

    one_names = [name_of(i, length=6, prefix="o") for i in range(100)]
    one_cities = [(cname, 1, []) for cname in one_names]
    one_roads = complete_dag_roads(one_names, lambda u, v: 10000)
    one_scenario = format_scenario(one_cities, one_roads)
    suite.add("09_max_output", "ten_max_flow_1010000", format_input([one_scenario] * 10))

    suite.add(
        "10_format",
        "extra_blank_lines_spaces",
        "\n\n  2  \n\n  2   4  \n  caracas   4   4 \n"
        " 1  2  2\n 1 3 2\n 2 3 2\n 2 4 1\n\n"
        "  valencia  4  5 \n 1 2 2\n 1 3 3\n 1 4 5\n 2 4 1\n 3 4 1\n\n"
        "  ronnys_work   caracas   4 \n ronnys_work valencia 5\n"
        " caracas ronnys_house 2\n valencia ronnys_house 3\n\n"
        " 1 2\n only 2 1\n 1 2 8\n ronnys_work only 9\n only ronnys_house 5 \n\n",
        raw=True,
        expected="Scenario #1: 4\nScenario #2: 5\n",
    )
    crlf_sample = sample_text.replace("\n", "\r\n")
    suite.add("10_format", "crlf_endings", crlf_sample, raw=True, expected=oracle(sample_text))
    suite.add("10_format", "leading_trailing_blank", "\n" + sample_text + "\n\n", raw=True, expected=oracle(sample_text))

    state_scenarios = []
    for idx in range(10):
        if idx % 2 == 0:
            s_names = [name_of(k, length=8, prefix="same") for k in range(100)]
            s_cities = [(cname, 30, [(j, j + 1, 10000 - idx * 500) for j in range(1, 30)]) for cname in s_names]
            s_roads = [(SOURCE_NAME, s_names[k], 10000) for k in range(100)] + [(s_names[k], SINK_NAME, 10000) for k in range(100)]
            state_scenarios.append(format_scenario(s_cities, s_roads))
        else:
            state_scenarios.append(
                format_scenario(
                    [("sameaaaa", 2, [])],
                    [(SOURCE_NAME, "sameaaaa", 10000), ("sameaaaa", SINK_NAME, 10000), (SOURCE_NAME, SINK_NAME, idx)],
                )
            )
    suite.add("11_state", "alternating_large_tiny_reused_names", format_input(state_scenarios))

    suite.add(
        "12_numeric",
        "many_parallel_10000",
        format_input([
            format_scenario(
                [("big", 1, [])],
                [(SOURCE_NAME, "big", 10000)] * 2500
                + [("big", SINK_NAME, 10000)] * 2500
                + [(SOURCE_NAME, SINK_NAME, 10000)] * 1000,
            )
        ]),
    )
    suite.add(
        "12_numeric",
        "mixed_single_and_capped",
        format_input([
            format_scenario(
                [(name_of(i, length=5, prefix="n"), 1 if i % 2 == 0 else 2, [] if i % 2 == 0 else [(1, 2, 1)]) for i in range(100)],
                [(SOURCE_NAME, name_of(i, length=5, prefix="n"), 10000) for i in range(100)]
                + [(name_of(i, length=5, prefix="n"), SINK_NAME, 10000) for i in range(100)],
            )
        ]),
    )

    long_scenarios = []
    for s_idx in range(10):
        l_names = [name_of(i + s_idx * 100, length=20) for i in range(100)]
        l_avenues = complete_city_avenues(30, lambda u, v, k=s_idx: ((u * 131 + v * 97 + k * 53) % 10000) + 1)
        l_cities = [(cname, 30, l_avenues) for cname in l_names]
        l_roads = complete_dag_roads(l_names, lambda u, v, k=s_idx: ((u * 29 + v * 71 + k * 19) % 10000) + 1)
        long_scenarios.append(format_scenario(l_cities, l_roads))
    suite.add("13_long_run", "ten_dense_varied_dags", format_input(long_scenarios))

    ext_names = [name_of(i + 5000, length=20) for i in range(100)]
    ext_avenues = complete_city_avenues(30, lambda u, v: 10000 if (u + v) % 2 == 0 else 9999)
    ext_cities = [(cname, 30, ext_avenues) for cname in ext_names]
    ext_roads = complete_dag_roads(ext_names, lambda u, v: 10000)
    suite.add("14_extreme", "max_input_and_max_output", format_input([format_scenario(ext_cities, ext_roads)] * 10))

    no_nl = sample_text.rstrip("\n")
    suite.add("15_envelope", "no_trailing_newline", no_nl, raw=True, expected=oracle(sample_text))
    suite.add(
        "15_envelope",
        "leading_zeros",
        "001\n002 004\ncaracas 04 04\n01 02 00002\n01 03 00002\n02 03 00002\n02 04 00001\n"
        "valencia 04 05\n01 02 00002\n01 03 00003\n01 04 00005\n02 04 00001\n03 04 00001\n"
        "ronnys_work caracas 00004\nronnys_work valencia 00005\ncaracas ronnys_house 00002\nvalencia ronnys_house 00003\n",
        raw=True,
        expected="Scenario #1: 4\n",
    )
    tabbed = sample_text.replace(" ", "\t")
    suite.add("15_envelope", "tabs_everywhere", tabbed, raw=True, expected=oracle(sample_text))
    suite.add(
        "15_envelope",
        "mixed_ws_crlf_no_eof_nl",
        sample_text.replace(" ", " \t ").replace("\n", " \r\n").rstrip("\r\n"),
        raw=True,
        expected=oracle(sample_text),
    )
    suite.add(
        "15_envelope",
        "nbsp_whitespace_in_tokens",
        sample_text.replace("1 3 5", "1\u00a03 5").replace("valencia 4", "valencia\u00a04"),
        raw=True,
        expected=oracle(sample_text),
    )

    rec_scenarios = []
    for s_idx in range(10):
        r_names = [name_of(i, length=10, prefix="rec") for i in range(100)]
        r_cities = [(cname, 30, [(j, j + 1, 5000 + s_idx) for j in range(1, 30)]) for cname in r_names]
        r_roads = [(SOURCE_NAME, r_names[0], 10000)]
        for i in range(99):
            r_roads.append((r_names[i], r_names[i + 1], 10000))
        r_roads.append((r_names[99], SINK_NAME, 10000))
        rec_scenarios.append(format_scenario(r_cities, r_roads))
    suite.add("16_recursion", "ten_chains_depth_202", format_input(rec_scenarios))

    mem_names = [name_of(i + 9000, length=20) for i in range(100)]
    mem_avenues = complete_city_avenues(30, lambda u, v: (u * v) % 10000 + 1)
    mem_cities = [(cname, 30, mem_avenues) for cname in mem_names]
    mem_roads = complete_dag_roads(mem_names, lambda u, v: ((u + 1) * (v + 3)) % 10000 + 1)
    suite.add("17_memory", "full_matrix_and_name_pool", format_input([format_scenario(mem_cities, mem_roads)] * 10))

    suite.skip(
        "18_precision",
        "All capacities, intersection indices, and flow values are exact positive integers with no floating-point arithmetic, division, or rounding in CDC12_A.",
    )

    col_names = generate_colliding_names(100, target_bucket=13)
    col_cities = [(cname, 2, [(1, 2, idx + 1)]) for idx, cname in enumerate(col_names)]
    col_roads = []
    for cname in col_names:
        col_roads.append((SOURCE_NAME, cname, 10000))
        col_roads.append((cname, SINK_NAME, 10000))
    suite.add("19_collision", "fnv1a_same_bucket_100", format_input([format_scenario(col_cities, col_roads)]))

    pref_names = [name_of(i, length=20, prefix="a" * 18) for i in range(100)]
    pref_cities = [(cname, 2, [(1, 2, 100 - idx)]) for idx, cname in enumerate(pref_names)]
    pref_roads = []
    for cname in pref_names:
        pref_roads.append((SOURCE_NAME, cname, 10000))
        pref_roads.append((cname, SINK_NAME, 10000))
    suite.add("19_collision", "shared_18char_prefix_100", format_input([format_scenario(pref_cities, pref_roads)]))

    suite.add(
        "20_heuristic_trap",
        "greedy_city_sum_vs_widest",
        format_input([
            format_scenario(
                [
                    (
                        "cityone",
                        12,
                        [(1, k, 2) for k in range(2, 12)] + [(k, 12, 2) for k in range(2, 12)],
                    )
                ],
                [(SOURCE_NAME, "cityone", 100), ("cityone", SINK_NAME, 100)],
            )
        ]),
    )
    suite.add(
        "20_heuristic_trap",
        "greedy_shortest_path_blocks_maxflow",
        format_input([
            format_scenario(
                [("u", 1, []), ("v", 1, []), ("w", 1, []), ("x", 1, [])],
                [
                    (SOURCE_NAME, "u", 5),
                    (SOURCE_NAME, "v", 5),
                    ("u", "w", 5),
                    ("v", "x", 5),
                    ("u", "x", 5),
                    ("w", SINK_NAME, 5),
                    ("x", SINK_NAME, 5),
                ],
            )
        ]),
    )

    report = suite.write()
    print(
        f"generated {report['case_count']} cases, "
        f"max_in={report['max_input_bytes']}B, "
        f"max_out={report['max_output_bytes']}B, "
        f"total_in={report['total_input_bytes']}B"
    )


if __name__ == "__main__":
    build_suite()
