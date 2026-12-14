#include <algorithm>
#include <cmath>
#include <cstdio>

static int a[200004];
static int shadow[200004];
static int cnt[200004];
static int ql[200004];
static int qr[200004];
static int qt[200004];
static int order[200004];
static int ans[200004];
static int upos[200004];
static int unew[200004];
static int uold[200004];
static int block;

static inline void addValue(int v, int &once) {
    cnt[v]++;
    if (cnt[v] == 1) once++;
    else if (cnt[v] == 2) once--;
}

static inline void removeValue(int v, int &once) {
    cnt[v]--;
    if (cnt[v] == 1) once++;
    else if (cnt[v] == 0) once--;
}

static bool before(int x, int y) {
    int bx = ql[x] / block;
    int by = ql[y] / block;
    if (bx != by) return bx < by;
    int rx = qr[x] / block;
    int ry = qr[y] / block;
    if (rx != ry) return (bx & 1) ? rx > ry : rx < ry;
    return ((bx + rx) & 1) ? qt[x] > qt[y] : qt[x] < qt[y];
}

static char outbuf[1 << 22];
static int outn;

static void emit(int value) {
    char digits[12];
    int len = 0;
    if (value == 0) digits[len++] = '0';
    while (value > 0) {
        digits[len++] = static_cast<char>('0' + value % 10);
        value /= 10;
    }
    while (len > 0) outbuf[outn++] = digits[--len];
    outbuf[outn++] = '\n';
}

int main() {
    int n, q;
    if (scanf("%d %d", &n, &q) != 2) return 0;
    for (int i = 0; i < n; i++) {
        if (scanf("%d", &a[i]) != 1) return 0;
        shadow[i] = a[i];
    }
    int queries = 0, updates = 0;
    for (int k = 0; k < q; k++) {
        int type, x, y;
        if (scanf("%d %d %d", &type, &x, &y) != 3) return 0;
        if (type == 1) {
            updates++;
            upos[updates] = x;
            unew[updates] = y;
            uold[updates] = shadow[x];
            shadow[x] = y;
        } else {
            ql[queries] = x;
            qr[queries] = y;
            qt[queries] = updates;
            order[queries] = queries;
            queries++;
        }
    }
    if (queries == 0) return 0;
    block = static_cast<int>(std::pow(static_cast<double>(n), 2.0 / 3.0));
    if (block < 1) block = 1;
    std::sort(order, order + queries, before);
    int cl = 0, cr = -1, ct = 0, once = 0;
    for (int k = 0; k < queries; k++) {
        const int id = order[k];
        const int tl = ql[id], tr = qr[id], tt = qt[id];
        while (ct < tt) {
            ct++;
            const int p = upos[ct], nv = unew[ct];
            if (cl <= p && p <= cr) {
                removeValue(a[p], once);
                addValue(nv, once);
            }
            a[p] = nv;
        }
        while (ct > tt) {
            const int p = upos[ct], ov = uold[ct];
            if (cl <= p && p <= cr) {
                removeValue(a[p], once);
                addValue(ov, once);
            }
            a[p] = ov;
            ct--;
        }
        while (cl > tl) {
            cl--;
            addValue(a[cl], once);
        }
        while (cr < tr) {
            cr++;
            addValue(a[cr], once);
        }
        while (cl < tl) {
            removeValue(a[cl], once);
            cl++;
        }
        while (cr > tr) {
            removeValue(a[cr], once);
            cr--;
        }
        ans[id] = once;
    }
    for (int k = 0; k < queries; k++) emit(ans[k]);
    if (outn > 0) fwrite(outbuf, 1, static_cast<size_t>(outn), stdout);
    return 0;
}
