#include <algorithm>
#include <cstdio>
#include <vector>

using namespace std;

struct PersistentTree {
    vector<int> leftChild;
    vector<int> rightChild;
    vector<int> count;
    int nodes;

    explicit PersistentTree(int capacity)
        : leftChild(capacity), rightChild(capacity), count(capacity), nodes(1) {}

    int update(int previous, int low, int high, int position) {
        int current = nodes++;
        leftChild[current] = leftChild[previous];
        rightChild[current] = rightChild[previous];
        count[current] = count[previous] + 1;
        if (low != high) {
            int middle = (low + high) / 2;
            if (position <= middle) {
                leftChild[current] = update(leftChild[previous], low, middle, position);
            } else {
                rightChild[current] = update(rightChild[previous], middle + 1, high, position);
            }
        }
        return current;
    }

    int kthSmallest(int rightRoot, int leftRoot, int low, int high, int k) const {
        if (low == high) {
            return low;
        }
        int middle = (low + high) / 2;
        int leftCount = count[leftChild[rightRoot]] - count[leftChild[leftRoot]];
        if (k <= leftCount) {
            return kthSmallest(leftChild[rightRoot], leftChild[leftRoot], low, middle, k);
        }
        return kthSmallest(rightChild[rightRoot], rightChild[leftRoot], middle + 1, high,
                           k - leftCount);
    }
};

int main() {
    int n;
    if (scanf("%d", &n) != 1) {
        return 0;
    }
    vector<int> label(n + 1);
    for (int i = 1; i <= n; ++i) {
        if (scanf("%d", &label[i]) != 1) {
            return 0;
        }
    }
    int edgeSlots = 2 * (n - 1);
    vector<int> head(n + 1, -1);
    vector<int> to(edgeSlots);
    vector<int> nextEdge(edgeSlots);
    int used = 0;
    for (int i = 0; i < n - 1; ++i) {
        int u, v;
        if (scanf("%d %d", &u, &v) != 2) {
            return 0;
        }
        to[used] = v;
        nextEdge[used] = head[u];
        head[u] = used++;
        to[used] = u;
        nextEdge[used] = head[v];
        head[v] = used++;
    }

    vector<int> order;
    order.reserve(n);
    vector<int> tin(n + 1, -1);
    vector<int> tout(n + 1, 0);
    vector<int> parent(n + 1, 0);
    vector<int> cursor(n + 1);
    for (int i = 1; i <= n; ++i) {
        cursor[i] = head[i];
    }
    vector<int> dfsStack;
    dfsStack.reserve(n);
    tin[1] = 0;
    order.push_back(1);
    dfsStack.push_back(1);
    while (!dfsStack.empty()) {
        int u = dfsStack.back();
        int &edge = cursor[u];
        bool descended = false;
        while (edge != -1) {
            int v = to[edge];
            edge = nextEdge[edge];
            if (v == parent[u]) {
                continue;
            }
            parent[v] = u;
            tin[v] = static_cast<int>(order.size());
            order.push_back(v);
            dfsStack.push_back(v);
            descended = true;
            break;
        }
        if (!descended && edge == -1) {
            tout[u] = static_cast<int>(order.size());
            dfsStack.pop_back();
        }
    }

    vector<int> sortedLabels(label.begin() + 1, label.end());
    sort(sortedLabels.begin(), sortedLabels.end());
    vector<int> rankOf(n + 1);
    vector<int> nodeOfRank(n + 1);
    for (int i = 1; i <= n; ++i) {
        rankOf[i] = static_cast<int>(lower_bound(sortedLabels.begin(), sortedLabels.end(),
                                                 label[i]) -
                                     sortedLabels.begin()) +
                    1;
        nodeOfRank[rankOf[i]] = i;
    }

    PersistentTree tree(n * 20 + 5);
    vector<int> root(n + 1, 0);
    for (int position = 0; position < n; ++position) {
        root[position + 1] = tree.update(root[position], 1, n, rankOf[order[position]]);
    }

    int m;
    if (scanf("%d", &m) != 1) {
        return 0;
    }
    for (int i = 0; i < m; ++i) {
        int x, k;
        if (scanf("%d %d", &x, &k) != 2) {
            return 0;
        }
        int rank = tree.kthSmallest(root[tout[x]], root[tin[x]], 1, n, k);
        printf("%d\n", nodeOfRank[rank]);
    }
    return 0;
}
