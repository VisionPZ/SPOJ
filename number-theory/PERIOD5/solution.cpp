#include <bits/stdc++.h>
using namespace std;
using i64 = long long;
using u64 = unsigned long long;
using u32 = uint32_t;
using i128 = __int128_t;

static const i64 MOD = 2000000778241LL;
static const i64 ROOT_G = 13;

static inline i64 mul(i64 a, i64 b) {
    return (i64)((i128)a * b % MOD);
}

static i64 modpow(i64 a, i64 e) {
    i64 r = 1;
    while (e) {
        if (e & 1) r = mul(r, a);
        a = mul(a, a);
        e >>= 1;
    }
    return r;
}

static void ntt(vector<i64>& a, bool invert) {
    int n = (int)a.size();
    for (int i = 1, j = 0; i < n; i += 1) {
        int bit = n >> 1;
        while (j & bit) { j ^= bit; bit >>= 1; }
        j ^= bit;
        if (i < j) swap(a[i], a[j]);
    }
    for (int len = 2; len <= n; len <<= 1) {
        i64 wlen = modpow(ROOT_G, (MOD - 1) / len);
        if (invert) wlen = modpow(wlen, MOD - 2);
        vector<i64> roots(len >> 1);
        roots[0] = 1;
        for (int j = 1; j < (len >> 1); j += 1) roots[j] = mul(roots[j - 1], wlen);
        for (int i = 0; i < n; i += len) {
            for (int j = 0; j < (len >> 1); j += 1) {
                i64 u = a[i + j];
                i64 v = mul(a[i + j + (len >> 1)], roots[j]);
                i64 x = u + v; if (x >= MOD) x -= MOD;
                i64 y = u - v; if (y < 0) y += MOD;
                a[i + j] = x;
                a[i + j + (len >> 1)] = y;
            }
        }
    }
    if (invert) {
        i64 invN = modpow(n, MOD - 2);
        for (i64& value : a) value = mul(value, invN);
    }
}

static inline void trim(vector<i64>& p) {
    while (!p.empty() && p.back() == 0) p.pop_back();
}

static vector<i64> polyMulSmall(const vector<i64>& a, const vector<i64>& b) {
    if (a.empty() || b.empty()) return {};
    int na = (int)a.size(), nb = (int)b.size();
    vector<i64> res(na + nb - 1, 0);
    for (int i = 0; i < na; i += 1) {
        i64 ai = a[i];
        if (ai == 0) continue;
        for (int j = 0; j < nb; j += 1) {
            res[i + j] = (res[i + j] + (i128)ai * b[j]) % MOD;
        }
    }
    trim(res);
    return res;
}

static vector<i64> multiply(vector<i64> a, vector<i64> b, int limit = -1) {
    if (a.empty() || b.empty()) return {};
    int need = (int)a.size() + (int)b.size() - 1;
    if ((i64)a.size() * (i64)b.size() <= 4096) {
        vector<i64> r = polyMulSmall(a, b);
        if (limit > 0 && (int)r.size() > limit) r.resize(limit);
        trim(r);
        return r;
    }
    int n = 1;
    while (n < need) n <<= 1;
    a.resize(n, 0);
    b.resize(n, 0);
    ntt(a, false);
    ntt(b, false);
    for (int i = 0; i < n; i += 1) a[i] = mul(a[i], b[i]);
    ntt(a, true);
    if (limit > 0 && (int)a.size() > limit) a.resize(limit);
    trim(a);
    return a;
}

static pair<vector<i64>, vector<i64>> divmod(vector<i64> a, const vector<i64>& b) {
    trim(a);
    int nb = (int)b.size();
    if ((int)a.size() < nb) return {{}, a};
    i64 invLead = (b.back() == 1) ? 1 : (b.back() == MOD - 1 ? MOD - 1 : modpow(b.back(), MOD - 2));
    int qlen = (int)a.size() - nb + 1;
    vector<i64> q(qlen, 0);
    for (int k = qlen - 1; k >= 0; k -= 1) {
        i64 ak = a[k + nb - 1];
        if (ak == 0) continue;
        i64 c = (invLead == 1) ? ak : (invLead == MOD - 1 ? (ak == 0 ? 0 : MOD - ak) : mul(ak, invLead));
        q[k] = c;
        for (int j = 0; j < nb; j += 1) {
            i64 sub = mul(c, b[j]);
            i64 val = a[k + j] - sub;
            if (val < 0) val += MOD;
            a[k + j] = val;
        }
    }
    a.resize(nb - 1);
    trim(a);
    trim(q);
    return {move(q), move(a)};
}

static vector<i64> polyMod(vector<i64> a, const vector<i64>& b) {
    trim(a);
    int nb = (int)b.size();
    if ((int)a.size() < nb) return a;
    i64 invLead = (b.back() == 1) ? 1 : (b.back() == MOD - 1 ? MOD - 1 : modpow(b.back(), MOD - 2));
    for (int k = (int)a.size() - nb; k >= 0; k -= 1) {
        i64 ak = a[k + nb - 1];
        if (ak == 0) continue;
        i64 c = (invLead == 1) ? ak : (invLead == MOD - 1 ? (ak == 0 ? 0 : MOD - ak) : mul(ak, invLead));
        for (int j = 0; j < nb; j += 1) {
            i64 sub = mul(c, b[j]);
            i64 val = a[k + j] - sub;
            if (val < 0) val += MOD;
            a[k + j] = val;
        }
    }
    a.resize(nb - 1);
    trim(a);
    return a;
}

static vector<i64> polySub(const vector<i64>& a, const vector<i64>& b) {
    vector<i64> res(max(a.size(), b.size()), 0);
    for (size_t i = 0; i < a.size(); i += 1) res[i] = a[i];
    for (size_t i = 0; i < b.size(); i += 1) {
        res[i] -= b[i];
        if (res[i] < 0) res[i] += MOD;
    }
    trim(res);
    return res;
}

static vector<i64> inverseMod(const vector<i64>& a, const vector<i64>& m) {
    vector<i64> r0 = m, r1 = a;
    vector<i64> s0 = {0}, s1 = {1};
    trim(r1);
    while (!r1.empty()) {
        auto qr = divmod(r0, r1);
        vector<i64> qs = polyMulSmall(qr.first, s1);
        vector<i64> sn = polySub(s0, qs);
        s0 = move(s1);
        s1 = move(sn);
        r0 = move(r1);
        r1 = move(qr.second);
    }
    if (r0.size() != 1) return {};
    i64 inv = modpow(r0[0], MOD - 2);
    for (i64& v : s0) v = mul(v, inv);
    trim(s0);
    return s0;
}

static vector<i64> buildProduct(const vector<vector<i64>>& polys, int l, int r) {
    if (l == r) return polys[l];
    int mid = (l + r) >> 1;
    return multiply(buildProduct(polys, l, mid), buildProduct(polys, mid + 1, r));
}

static const int inputBlockBytes = 1 << 16;
static string inputData;

static void readInput() {
    char block[inputBlockBytes];
    size_t count = 0;
    while ((count = fread(block, 1, inputBlockBytes, stdin)) > 0) {
        inputData.append(block, count);
    }
}

static size_t scanPos = 0;

static i64 nextInteger() {
    while (scanPos < inputData.size() && (inputData[scanPos] < '0' || inputData[scanPos] > '9') && inputData[scanPos] != '-') scanPos += 1;
    bool negative = false;
    if (scanPos < inputData.size() && inputData[scanPos] == '-') { negative = true; scanPos += 1; }
    i64 value = 0;
    while (scanPos < inputData.size() && inputData[scanPos] >= '0' && inputData[scanPos] <= '9') {
        value = value * 10 + (inputData[scanPos] - '0');
        scanPos += 1;
    }
    return negative ? -value : value;
}

int main() {
    readInput();
    int N = (int)nextInteger();
    int samples = N * N;
    vector<i64> y(samples);
    for (int i = 0; i < samples; i += 1) y[i] = nextInteger();
    vector<u32> queries(samples);
    for (int i = 0; i < samples; i += 1) queries[i] = (u32)nextInteger();

    vector<vector<i64>> Qm(N + 1);
    for (int m = 1; m <= N; m += 1) {
        vector<i64> den = {1};
        for (int d = 1; d < m; d += 1) {
            if (m % d == 0) den = polyMulSmall(den, Qm[d]);
        }
        vector<i64> num(m + 1, 0);
        num[0] = MOD - 1;
        num[m] = 1;
        auto qr = divmod(num, den);
        Qm[m] = move(qr.first);
        reverse(Qm[m].begin(), Qm[m].end());
    }

    vector<i64> poly = buildProduct(Qm, 1, N);
    int D = (int)poly.size() - 1;

    vector<i64> ypart(D);
    for (int i = 0; i < D; i += 1) {
        i64 v = y[i] % MOD;
        if (v < 0) v += MOD;
        ypart[i] = v;
    }
    vector<i64> A = multiply(ypart, poly, D);
    A.resize(D, 0);

    vector<i64> polyDeriv(D, 0);
    for (int i = 1; i <= D; i += 1) {
        polyDeriv[i - 1] = mul(poly[i], i);
    }

    vector<vector<i64>> comp(N + 1);
    for (int m = 1; m <= N; m += 1) {
        const vector<i64>& qm = Qm[m];
        int ph = (int)qm.size() - 1;

        vector<i64> Afold(m, 0), Pfold(m, 0);
        for (int k = 0; k < D; k += m) {
            int lim = min(m, D - k);
            for (int r = 0; r < lim; r += 1) {
                i64 va = Afold[r] + A[k + r];
                if (va >= MOD) va -= MOD;
                Afold[r] = va;
                i64 vp = Pfold[r] + polyDeriv[k + r];
                if (vp >= MOD) vp -= MOD;
                Pfold[r] = vp;
            }
        }

        vector<i64> Arem = polyMod(move(Afold), qm);
        vector<i64> Prem = polyMod(move(Pfold), qm);

        vector<i64> qmDeriv(ph, 0);
        for (int i = 1; i <= ph; i += 1) qmDeriv[i - 1] = mul(qm[i], i);
        trim(qmDeriv);

        vector<i64> invP = inverseMod(Prem, qm);
        vector<i64> Aq = polyMod(polyMulSmall(Arem, qmDeriv), qm);
        vector<i64> Am = polyMod(polyMulSmall(Aq, invP), qm);

        vector<i64> num(m + 1, 0);
        num[0] = 1;
        num[m] = MOD - 1;
        auto qr = divmod(num, qm);
        vector<i64> Sm = move(qr.first);

        vector<i64> U = polyMulSmall(Am, Sm);
        U.resize(m, 0);
        comp[m] = move(U);
    }

    string output;
    output.reserve(samples * 13);
    char numBuf[32];
    for (int qi = 0; qi < samples; qi += 1) {
        u32 x = queries[qi];
        i64 total = 0;
        for (int m = 1; m <= N; m += 1) {
            total += comp[m][x % (u32)m];
        }
        total %= MOD;
        if (total > MOD / 2) total -= MOD;
        if (total < 0) {
            output.push_back('-');
            total = -total;
        }
        int len = 0;
        if (total == 0) {
            numBuf[len++] = '0';
        } else {
            while (total > 0) {
                numBuf[len++] = (char)('0' + (total % 10));
                total /= 10;
            }
        }
        while (len > 0) output.push_back(numBuf[--len]);
        output.push_back(qi + 1 == samples ? '\n' : ' ');
    }
    fwrite(output.data(), 1, output.size(), stdout);
    return 0;
}
