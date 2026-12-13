#include <cstdio>
#include <cstring>

static const int MAXN = 100002;

static int child[MAXN][2];
static int parent[MAXN];
static int stack[MAXN];
static bool reversed[MAXN];

static bool is_root(int x) {
    int p = parent[x];
    return p == 0 || (child[p][0] != x && child[p][1] != x);
}

static void apply_reverse(int x) {
    if (x == 0) return;
    int t = child[x][0];
    child[x][0] = child[x][1];
    child[x][1] = t;
    reversed[x] = !reversed[x];
}

static void push_down(int x) {
    if (!reversed[x]) return;
    apply_reverse(child[x][0]);
    apply_reverse(child[x][1]);
    reversed[x] = false;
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
    int top = 0;
    stack[top++] = x;
    for (int y = x; !is_root(y); y = parent[y]) stack[top++] = parent[y];
    while (top > 0) push_down(stack[--top]);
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

static void access(int x) {
    for (int y = 0; x != 0; y = x, x = parent[x]) {
        splay(x);
        child[x][1] = y;
    }
}

static void make_root(int x) {
    access(x);
    splay(x);
    apply_reverse(x);
}

static int find_root(int x) {
    access(x);
    splay(x);
    for (;;) {
        push_down(x);
        if (child[x][0] == 0) break;
        x = child[x][0];
    }
    splay(x);
    return x;
}

static void link(int x, int y) {
    make_root(x);
    if (find_root(y) != x) parent[x] = y;
}

static void cut(int x, int y) {
    make_root(x);
    access(y);
    splay(y);
    if (child[y][0] == x && child[x][1] == 0) {
        child[y][0] = 0;
        parent[x] = 0;
    }
}

int main() {
    int n, m;
    while (std::scanf("%d %d", &n, &m) == 2) {
        std::memset(child, 0, sizeof(int) * 2 * static_cast<size_t>(n + 1));
        std::memset(parent, 0, sizeof(int) * static_cast<size_t>(n + 1));
        std::memset(reversed, 0, sizeof(bool) * static_cast<size_t>(n + 1));
        for (int i = 0; i < m; i++) {
            char operation[8];
            int a, b;
            if (std::scanf("%7s %d %d", operation, &a, &b) != 3) return 0;
            if (operation[0] == 'a') {
                link(a, b);
            } else if (operation[0] == 'r') {
                cut(a, b);
            } else {
                std::printf("%s\n", find_root(a) == find_root(b) ? "YES" : "NO");
            }
        }
    }
    return 0;
}
