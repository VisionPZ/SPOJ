#include <cstdio>
#include <vector>
#include <algorithm>

using namespace std;

static const int BITS = 20;
static const int MAXN = 100000;
static const int MAXNODE = MAXN * (BITS + 2) + 5;

static int child0[MAXNODE];
static int child1[MAXNODE];
static int countv[MAXNODE];
static int lazyXor[MAXNODE];
static int nodeCount = 0;

static int newNode() {
    ++nodeCount;
    child0[nodeCount] = 0;
    child1[nodeCount] = 0;
    countv[nodeCount] = 0;
    lazyXor[nodeCount] = 0;
    return nodeCount;
}

static void pushDown(int root, int bit) {
    int pending = lazyXor[root];
    if (!pending) return;
    lazyXor[root] = 0;
    if ((pending >> bit) & 1) {
        int swapped = child0[root];
        child0[root] = child1[root];
        child1[root] = swapped;
    }
    int low = pending & ((1 << bit) - 1);
    if (child0[root]) lazyXor[child0[root]] ^= low;
    if (child1[root]) lazyXor[child1[root]] ^= low;
}

static int mergeTrie(int a, int b, int bit) {
    if (!a) return b;
    if (!b) return a;
    if (bit < 0) {
        countv[a] = 1;
        return a;
    }
    pushDown(a, bit);
    pushDown(b, bit);
    child0[a] = mergeTrie(child0[a], child0[b], bit - 1);
    child1[a] = mergeTrie(child1[a], child1[b], bit - 1);
    countv[a] = countv[child0[a]] + countv[child1[a]];
    return a;
}

static int insertValue(int root, int value, int bit) {
    if (!root) root = newNode();
    if (bit < 0) {
        countv[root] = 1;
        return root;
    }
    pushDown(root, bit);
    if ((value >> bit) & 1) {
        child1[root] = insertValue(child1[root], value, bit - 1);
    } else {
        child0[root] = insertValue(child0[root], value, bit - 1);
    }
    countv[root] = countv[child0[root]] + countv[child1[root]];
    return root;
}

static int mexWithXor(int root, int xorValue) {
    int result = 0;
    for (int bit = BITS - 1; bit >= 0 && root; --bit) {
        pushDown(root, bit);
        int side = (xorValue >> bit) & 1;
        int zeroSide = side ? child1[root] : child0[root];
        if (zeroSide && countv[zeroSide] == (1 << bit)) {
            result |= 1 << bit;
            root = side ? child0[root] : child1[root];
        } else {
            root = zeroSide;
        }
    }
    return result;
}

int main() {
    int n;
    if (scanf("%d", &n) != 1) return 0;
    vector<int> color(n + 1);
    for (int i = 1; i <= n; ++i) {
        if (scanf("%d", &color[i]) != 1) return 0;
    }
    vector<vector<int>> adj(n + 1);
    for (int i = 0; i < n - 1; ++i) {
        int u, v;
        if (scanf("%d %d", &u, &v) != 2) return 0;
        adj[u].push_back(v);
        adj[v].push_back(u);
    }
    vector<int> parent(n + 1, -1);
    vector<int> order;
    order.reserve(n);
    vector<int> stack;
    stack.push_back(1);
    parent[1] = 0;
    while (!stack.empty()) {
        int u = stack.back();
        stack.pop_back();
        order.push_back(u);
        for (int w : adj[u]) {
            if (w != parent[u]) {
                parent[w] = u;
                stack.push_back(w);
            }
        }
    }
    vector<int> nearestWhite(n + 1, -1);
    for (int u : order) {
        for (int w : adj[u]) {
            if (parent[w] == u) {
                nearestWhite[w] = (color[u] == 0) ? u : nearestWhite[u];
            }
        }
    }
    vector<int> rootTrie(n + 1, 0);
    vector<int> grundy(n + 1, 0);
    vector<int> childXor(n + 1, 0);
    vector<int> keyValue(n + 1, 0);
    int total = 0;
    for (int index = n - 1; index >= 0; --index) {
        int u = order[index];
        if (color[u] != 0) continue;
        int root = insertValue(rootTrie[u], 0, BITS - 1);
        grundy[u] = mexWithXor(root, childXor[u]);
        keyValue[u] = childXor[u] ^ grundy[u];
        lazyXor[root] ^= keyValue[u];
        rootTrie[u] = root;
        int up = nearestWhite[u];
        if (up == -1) {
            total ^= grundy[u];
        } else {
            rootTrie[up] = mergeTrie(rootTrie[up], root, BITS - 1);
            childXor[up] ^= grundy[u];
        }
    }
    if (total == 0) {
        printf("-1\n");
        return 0;
    }
    vector<int> pathXor(n + 1, 0);
    vector<int> treeRoot(n + 1, 0);
    vector<int> need(n + 1, 0);
    for (int u : order) {
        if (color[u] != 0) continue;
        int up = nearestWhite[u];
        if (up == -1) {
            pathXor[u] = 0;
            treeRoot[u] = u;
            need[u] = childXor[u] ^ total ^ grundy[u];
        } else {
            pathXor[u] = pathXor[up] ^ keyValue[u];
            treeRoot[u] = treeRoot[up];
        }
    }
    vector<int> answer;
    for (int u = 1; u <= n; ++u) {
        if (color[u] != 0) continue;
        if (pathXor[u] == need[treeRoot[u]]) answer.push_back(u);
    }
    sort(answer.begin(), answer.end());
    for (int u : answer) {
        printf("%d\n", u);
    }
    return 0;
}
