#include <cstdio>

const int MOD = 10007;
const int MAXN = 100005;

int n;
int seg_sum[4 * MAXN];
int lazy_a[4 * MAXN];
int lazy_b[4 * MAXN];
int lazy_c[4 * MAXN];
int prefix_i[MAXN];
int prefix_sq[MAXN];

void apply(int node, int left, int right, int a, int b, int c) {
    long long count = right - left + 1;
    long long sum_i = (prefix_i[right + 1] - prefix_i[left] + MOD) % MOD;
    long long sum_sq = (prefix_sq[right + 1] - prefix_sq[left] + MOD) % MOD;
    long long delta = (long long)a * sum_sq + (long long)b * sum_i + (long long)c * count;
    seg_sum[node] = (int)((seg_sum[node] + delta) % MOD);
    lazy_a[node] = (lazy_a[node] + a) % MOD;
    lazy_b[node] = (lazy_b[node] + b) % MOD;
    lazy_c[node] = (lazy_c[node] + c) % MOD;
}

void push(int node, int left, int right) {
    if (lazy_a[node] == 0 && lazy_b[node] == 0 && lazy_c[node] == 0) return;
    if (left == right) return;
    int mid = (left + right) / 2;
    apply(node * 2, left, mid, lazy_a[node], lazy_b[node], lazy_c[node]);
    apply(node * 2 + 1, mid + 1, right, lazy_a[node], lazy_b[node], lazy_c[node]);
    lazy_a[node] = 0;
    lazy_b[node] = 0;
    lazy_c[node] = 0;
}

void update(int node, int left, int right, int ql, int qr, int a, int b, int c) {
    if (ql <= left && right <= qr) {
        apply(node, left, right, a, b, c);
        return;
    }
    push(node, left, right);
    int mid = (left + right) / 2;
    if (ql <= mid) update(node * 2, left, mid, ql, qr, a, b, c);
    if (qr > mid) update(node * 2 + 1, mid + 1, right, ql, qr, a, b, c);
    seg_sum[node] = (seg_sum[node * 2] + seg_sum[node * 2 + 1]) % MOD;
}

int query(int node, int left, int right, int ql, int qr) {
    if (ql <= left && right <= qr) return seg_sum[node];
    push(node, left, right);
    int mid = (left + right) / 2;
    int result = 0;
    if (ql <= mid) result += query(node * 2, left, mid, ql, qr);
    if (qr > mid) result += query(node * 2 + 1, mid + 1, right, ql, qr);
    return result % MOD;
}

int main() {
    int m;
    if (scanf("%d %d", &n, &m) != 2) return 0;
    for (int i = 0; i < n; ++i) {
        prefix_i[i + 1] = (prefix_i[i] + i) % MOD;
        prefix_sq[i + 1] = (int)((prefix_sq[i] + (long long)i * i) % MOD);
    }
    for (int q = 0; q < m; ++q) {
        int kind;
        if (scanf("%d", &kind) != 1) return 0;
        if (kind == 0) {
            int x0, x1, a, b, c;
            if (scanf("%d %d %d %d %d", &x0, &x1, &a, &b, &c) != 5) return 0;
            update(1, 0, n - 1, x0, x1, a, b, c);
        } else {
            int x0, x1;
            if (scanf("%d %d", &x0, &x1) != 2) return 0;
            printf("%d\n", query(1, 0, n - 1, x0, x1));
        }
    }
    return 0;
}
