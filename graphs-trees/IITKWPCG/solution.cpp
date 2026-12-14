#include <algorithm>
#include <cstdio>
#include <vector>

struct Edge {
    int from;
    int to;
    int exponent;
};

class DisjointSet {
public:
    explicit DisjointSet(int size) : parent_(size), rank_(size, 0) {
        for (int index = 0; index < size; ++index) {
            parent_[index] = index;
        }
    }

    int find(int node) {
        while (parent_[node] != node) {
            parent_[node] = parent_[parent_[node]];
            node = parent_[node];
        }
        return node;
    }

    bool unite(int first, int second) {
        first = find(first);
        second = find(second);
        if (first == second) {
            return false;
        }
        if (rank_[first] < rank_[second]) {
            std::swap(first, second);
        }
        parent_[second] = first;
        if (rank_[first] == rank_[second]) {
            ++rank_[first];
        }
        return true;
    }

private:
    std::vector<int> parent_;
    std::vector<int> rank_;
};

int main() {
    static char inputBuffer[1 << 20];
    if (std::setvbuf(stdin, inputBuffer, _IOFBF, sizeof(inputBuffer)) != 0) {
        return 0;
    }
    int caseCount;
    if (std::scanf("%d", &caseCount) != 1) {
        return 0;
    }
    while (caseCount-- > 0) {
        int cities;
        int roads;
        if (std::scanf("%d %d", &cities, &roads) != 2) {
            return 0;
        }
        std::vector<Edge> edges(static_cast<std::size_t>(roads));
        for (int index = 0; index < roads; ++index) {
            long long cost;
            if (std::scanf("%d %d %lld", &edges[index].from, &edges[index].to,
                           &cost) != 3) {
                return 0;
            }
            edges[index].exponent =
                __builtin_ctzll(static_cast<unsigned long long>(cost));
        }
        std::sort(edges.begin(), edges.end(),
                  [](const Edge &left, const Edge &right) {
                      return left.exponent < right.exponent;
                  });
        DisjointSet components(cities + 1);
        long long total = 0;
        int used = 0;
        for (const Edge &edge : edges) {
            if (components.unite(edge.from, edge.to)) {
                total += edge.exponent;
                ++used;
                if (used == cities - 1) {
                    break;
                }
            }
        }
        std::printf("%lld\n", total + 1);
    }
    return 0;
}
