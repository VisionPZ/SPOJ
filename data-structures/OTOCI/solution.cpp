#include <algorithm>
#include <cstdio>

static const int MAXN = 30005;

static int parent[MAXN];
static int child[MAXN][2];
static int value[MAXN];
static long long total[MAXN];
static bool reversed[MAXN];

static int representative[MAXN];

static int find_set(int x) {
    while (representative[x] != x) {
        representative[x] = representative[representative[x]];
        x = representative[x];
    }
    return x;
}

static bool is_root(int x) {
    int p = parent[x];
    return p == 0 || (child[p][0] != x && child[p][1] != x);
}

static void push(int x) {
    if (!reversed[x]) return;
    int left = child[x][0];
    int right = child[x][1];
    child[x][0] = right;
    child[x][1] = left;
    if (left != 0) reversed[left] = !reversed[left];
    if (right != 0) reversed[right] = !reversed[right];
    reversed[x] = false;
}

static void pull(int x) {
    total[x] = total[child[x][0]] + total[child[x][1]] + value[x];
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
    pull(y);
    pull(x);
}

static void splay(int x) {
    static int stack[MAXN];
    int top = 0;
    int y = x;
    stack[top++] = y;
    while (!is_root(y)) {
        y = parent[y];
        stack[top++] = y;
    }
    while (top > 0) push(stack[--top]);
    while (!is_root(x)) {
        int p = parent[x];
        int g = parent[p];
        if (!is_root(p)) {
            bool zig_zag = (child[p][0] == x) != (child[g][0] == p);
            rotate(zig_zag ? x : p);
        }
        rotate(x);
    }
}

static void access(int x) {
    int last = 0;
    int y = x;
    while (y != 0) {
        splay(y);
        child[y][1] = last;
        pull(y);
        last = y;
        y = parent[y];
    }
    splay(x);
}

static void make_root(int x) {
    access(x);
    reversed[x] = !reversed[x];
}

static void link(int a, int b) {
    make_root(a);
    parent[a] = b;
}

static void update(int a, int new_value) {
    access(a);
    value[a] = new_value;
    pull(a);
}

static long long path_sum(int a, int b) {
    make_root(a);
    access(b);
    return total[b];
}

int main() {
    int n;
    if (std::scanf("%d", &n) != 1) return 0;
    for (int i = 1; i <= n; i++) {
        int penguins;
        if (std::scanf("%d", &penguins) != 1) return 0;
        value[i] = penguins;
        total[i] = penguins;
        representative[i] = i;
    }
    int q;
    if (std::scanf("%d", &q) != 1) return 0;
    for (int i = 0; i < q; i++) {
        char operation[16];
        int a, b;
        if (std::scanf("%15s %d %d", operation, &a, &b) != 3) return 0;
        if (operation[0] == 'b') {
            int root_a = find_set(a);
            int root_b = find_set(b);
            if (root_a == root_b) {
                std::printf("no\n");
            } else {
                representative[root_a] = root_b;
                link(a, b);
                std::printf("yes\n");
            }
        } else if (operation[0] == 'p') {
            update(a, b);
        } else {
            if (find_set(a) != find_set(b)) {
                std::printf("impossible\n");
            } else {
                std::printf("%lld\n", path_sum(a, b));
            }
        }
    }
    return 0;
}
