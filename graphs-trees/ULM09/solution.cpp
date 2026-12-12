#include <algorithm>
#include <cstdio>
#include <vector>

struct Edge {
    int from;
    int to;
    int weight;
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
    int junctions = 0;
    int roads = 0;
    while (std::scanf("%d %d", &junctions, &roads) == 2) {
        if (junctions == 0 && roads == 0) {
            break;
        }
        std::vector<Edge> edges(static_cast<std::size_t>(roads));
        long long total = 0;
        for (int index = 0; index < roads; ++index) {
            if (std::scanf("%d %d %d", &edges[index].from, &edges[index].to,
                           &edges[index].weight) != 3) {
                return 1;
            }
            total += edges[index].weight;
        }
        std::sort(edges.begin(), edges.end(), [](const Edge &left, const Edge &right) {
            return left.weight < right.weight;
        });
        DisjointSet components(junctions);
        long long kept = 0;
        int used = 0;
        for (const Edge &edge : edges) {
            if (components.unite(edge.from, edge.to)) {
                kept += edge.weight;
                ++used;
                if (used == junctions - 1) {
                    break;
                }
            }
        }
        std::printf("%lld\n", total - kept);
    }
    return 0;
}
