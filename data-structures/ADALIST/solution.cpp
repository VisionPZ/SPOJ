#include <cstdint>
#include <cstdio>

static const int MAX_NODES = 600005;

static int leftChild[MAX_NODES];
static int rightChild[MAX_NODES];
static int subtreeSize[MAX_NODES];
static int nodeValue[MAX_NODES];
static std::uint32_t nodePriority[MAX_NODES];

static int nodeCount = 0;
static std::uint64_t rngState = 0x243f6a8885a308d3ULL;

static std::uint32_t nextRandom() {
    rngState += 0x9e3779b97f4a7c15ULL;
    std::uint64_t z = rngState;
    z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL;
    z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL;
    return static_cast<std::uint32_t>((z ^ (z >> 31)) >> 32);
}

static int newNode(int value) {
    ++nodeCount;
    leftChild[nodeCount] = 0;
    rightChild[nodeCount] = 0;
    subtreeSize[nodeCount] = 1;
    nodeValue[nodeCount] = value;
    nodePriority[nodeCount] = nextRandom();
    return nodeCount;
}

static void pull(int t) {
    subtreeSize[t] = 1 + subtreeSize[leftChild[t]] + subtreeSize[rightChild[t]];
}

static void split(int t, int k, int &a, int &b) {
    if (t == 0) {
        a = 0;
        b = 0;
        return;
    }
    if (subtreeSize[leftChild[t]] >= k) {
        split(leftChild[t], k, a, leftChild[t]);
        b = t;
    } else {
        split(rightChild[t], k - subtreeSize[leftChild[t]] - 1, rightChild[t], b);
        a = t;
    }
    pull(t);
}

static int merge(int a, int b) {
    if (a == 0 || b == 0) {
        return a == 0 ? b : a;
    }
    if (nodePriority[a] > nodePriority[b]) {
        rightChild[a] = merge(rightChild[a], b);
        pull(a);
        return a;
    }
    leftChild[b] = merge(a, leftChild[b]);
    pull(b);
    return b;
}

static int kth(int t, int k) {
    while (t != 0) {
        int leftSize = subtreeSize[leftChild[t]];
        if (k <= leftSize) {
            t = leftChild[t];
        } else if (k == leftSize + 1) {
            return t;
        } else {
            k -= leftSize + 1;
            t = rightChild[t];
        }
    }
    return 0;
}

int main() {
    int n = 0;
    int q = 0;
    while (std::scanf("%d %d", &n, &q) == 2) {
        nodeCount = 0;
        int root = 0;
        for (int i = 0; i < n; ++i) {
            int value = 0;
            if (std::scanf("%d", &value) != 1) {
                return 0;
            }
            root = merge(root, newNode(value));
        }
        for (int i = 0; i < q; ++i) {
            int type = 0;
            if (std::scanf("%d", &type) != 1) {
                return 0;
            }
            if (type == 1) {
                int k = 0;
                int x = 0;
                if (std::scanf("%d %d", &k, &x) != 2) {
                    return 0;
                }
                int first = 0;
                int second = 0;
                split(root, k - 1, first, second);
                root = merge(merge(first, newNode(x)), second);
            } else if (type == 2) {
                int k = 0;
                if (std::scanf("%d", &k) != 1) {
                    return 0;
                }
                int first = 0;
                int second = 0;
                int middle = 0;
                int last = 0;
                split(root, k - 1, first, second);
                split(second, 1, middle, last);
                root = merge(first, last);
            } else {
                int k = 0;
                if (std::scanf("%d", &k) != 1) {
                    return 0;
                }
                std::printf("%d\n", nodeValue[kth(root, k)]);
            }
        }
    }
    return 0;
}
