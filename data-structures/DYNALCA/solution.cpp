#include <cstdio>

static const int MAXN = 100005;

static int parent[MAXN];
static int child[MAXN][2];

static bool is_root(int x) {
    int p = parent[x];
    return p == 0 || (child[p][0] != x && child[p][1] != x);
}

static void rotate(int x) {
    int y = parent[x];
    int z = parent[y];
    int direction = child[y][1] == x;
    int middle = child[x][direction ^ 1];
    if (!is_root(y)) child[z][child[z][1] == y] = x;
    parent[x] = z;
    child[x][direction ^ 1] = y;
    parent[y] = x;
    child[y][direction] = middle;
    if (middle != 0) parent[middle] = y;
}

static void splay(int x) {
    while (!is_root(x)) {
        int y = parent[x];
        int z = parent[y];
        if (!is_root(y)) {
            bool zig_zag = (child[y][0] == x) != (child[z][0] == y);
            rotate(zig_zag ? x : y);
        }
        rotate(x);
    }
}

static int access(int x) {
    int last = 0;
    while (x != 0) {
        splay(x);
        child[x][1] = last;
        last = x;
        x = parent[x];
    }
    return last;
}

int main() {
    int n, m;
    if (std::scanf("%d %d", &n, &m) != 2) return 0;
    (void)n;
    for (int i = 0; i < m; i++) {
        char operation[8];
        int a, b;
        if (std::scanf("%7s", operation) != 1) return 0;
        if (operation[0] == 'l' && operation[1] == 'i') {
            if (std::scanf("%d %d", &a, &b) != 2) return 0;
            access(a);
            parent[a] = b;
        } else if (operation[0] == 'c') {
            if (std::scanf("%d", &a) != 1) return 0;
            access(a);
            splay(a);
            int left = child[a][0];
            child[a][0] = 0;
            if (left != 0) parent[left] = 0;
        } else {
            if (std::scanf("%d %d", &a, &b) != 2) return 0;
            access(a);
            std::printf("%d\n", access(b));
        }
    }
    return 0;
}
