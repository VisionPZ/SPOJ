#include <algorithm>
#include <cstdint>
#include <cstdio>

namespace {

const int MAX_NODES = 100005;
const int NEG_INF = -2147483647 - 1;

struct Node {
    int value;
    int best;
    int size;
    unsigned priority;
    int left;
    int right;
};

Node nodes[MAX_NODES];
int node_count = 0;
std::uint64_t rng_state = 0x9e3779b97f4a7c15ULL;

unsigned next_priority() {
    rng_state += 0x9e3779b97f4a7c15ULL;
    std::uint64_t z = rng_state;
    z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL;
    z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL;
    return static_cast<unsigned>((z ^ (z >> 31)) >> 32);
}

int size_of(int node) { return node == 0 ? 0 : nodes[node].size; }

int best_of(int node) { return node == 0 ? NEG_INF : nodes[node].best; }

void update(int node) {
    nodes[node].size = 1 + size_of(nodes[node].left) + size_of(nodes[node].right);
    nodes[node].best = std::max(nodes[node].value,
                                std::max(best_of(nodes[node].left), best_of(nodes[node].right)));
}

int make_node(int value) {
    ++node_count;
    nodes[node_count].value = value;
    nodes[node_count].best = value;
    nodes[node_count].size = 1;
    nodes[node_count].priority = next_priority();
    nodes[node_count].left = 0;
    nodes[node_count].right = 0;
    return node_count;
}

void split(int node, int count, int &left_part, int &right_part) {
    if (node == 0) {
        left_part = 0;
        right_part = 0;
        return;
    }
    if (size_of(nodes[node].left) >= count) {
        split(nodes[node].left, count, left_part, nodes[node].left);
        right_part = node;
        update(right_part);
    } else {
        split(nodes[node].right, count - size_of(nodes[node].left) - 1, nodes[node].right,
              right_part);
        left_part = node;
        update(left_part);
    }
}

int merge(int left_part, int right_part) {
    if (left_part == 0) {
        return right_part;
    }
    if (right_part == 0) {
        return left_part;
    }
    if (nodes[left_part].priority > nodes[right_part].priority) {
        nodes[left_part].right = merge(nodes[left_part].right, right_part);
        update(left_part);
        return left_part;
    }
    nodes[right_part].left = merge(left_part, nodes[right_part].left);
    update(right_part);
    return right_part;
}

}

int main() {
    int n;
    while (std::scanf("%d", &n) == 1) {
        node_count = 0;
        int root = 0;
        for (int i = 0; i < n; ++i) {
            char kind;
            if (std::scanf(" %c", &kind) != 1) {
                return 0;
            }
            int x;
            int y;
            if (std::scanf("%d %d", &x, &y) != 2) {
                return 0;
            }
            if (kind == 'A') {
                int left_part;
                int right_part;
                split(root, y - 1, left_part, right_part);
                root = merge(merge(left_part, make_node(x)), right_part);
            } else {
                int left_part;
                int middle;
                int right_part;
                split(root, y, left_part, right_part);
                split(left_part, x - 1, left_part, middle);
                std::printf("%d\n", best_of(middle));
                root = merge(merge(left_part, middle), right_part);
            }
        }
    }
    return 0;
}
