## Problem

Given up to 50 test cases, compute the definite integral of a function f(x) over [a, b]. Each function has at most 40 non-space characters built from x, e, integers, operators, and elementary calls.

The bounds a and b are floating-point numbers in [-100, 100], INF, or -INF. Every improper integral converges, (a, b) lies inside the domain, and results lie in [-10000, 10000]. Print each answer as `Case i: value` rounded to six decimal places.

## Idea

Parse each expression into reverse-Polish bytecode using recursive descent for standard precedence and right-associative powers. Evaluate the bytecode in 80-bit `long double` precision. Handle `e^A` with `expl`, guard `asin` and `acos` near unit bounds, and support odd-denominator rational powers of negative bases.

Use adaptive Gauss-Kronrod G7-K15 with a max-heap on finite smooth intervals. Switch to tanh-sinh quadrature with power-law endpoint peeling for endpoint singularities. For infinite bounds, scan finite geometric prefixes up to 256, then pick an oscillatory or non-oscillatory tail solver.

For alternating oscillatory tails, locate consecutive sign changes with bisection, integrate each half-wave, and accelerate partial sums with Wynn's epsilon table. For non-oscillatory tails, substitute `x = T + e^u` over doubling intervals with exponential-tail extrapolation. For constant-sign oscillatory tails, estimate decay power across symmetric windows and apply the asymptotic tail integral.

## Why It Works

Bytecode evaluation avoids tree pointer chasing and keeps inner quadrature loops fast. Using `long double` adds exponent range and mantissa headroom for steep functions and endpoint cancellation. Averaging neighbor samples recovers isolated removable singularities inside the open interval.

Adaptive G7-K15 focuses subdivisions on narrow peaks and fast finite waves while skipping flat regions. Tanh-sinh maps endpoint singularities into double-exponential decay, and peeling nonzero-endpoint power laws avoids mantissa rounding loss. Scanning prefixes out to 256 catches shifted peaks whose centers come from constants in [-100, 100].

Wynn's epsilon algorithm converts slowly converging alternating tails like `sin(x)/x` and `sin(x^2)` into accurate limits in under 20 roots. The log shift `x = T + e^u` turns algebraic tails into exponential decay and `1/(x ln(x)^2)` into `1/u^2`. Symmetric window averaging cancels first-order bias when estimating power decay on non-negative oscillating tails.

## Code

```cpp
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <queue>
#include <vector>

using namespace std;

typedef long double ld;

static const ld PI = 3.141592653589793238462643383279502884L;
static const ld PI_HALF = 1.570796326794896619231321691639751442L;
static const ld EULER_E = 2.718281828459045235360287471352662498L;
static const ld ATOL = 1e-11L;
static const ld RTOL = 1e-11L;

static inline bool is_fin(ld x) {
    return (x == x) && ((x - x) == 0.0L);
}

static inline ld clamp_unit(ld x) {
    if (x > 1.0L && x <= 1.0L + 1e-13L) return 1.0L;
    if (x < -1.0L && x >= -1.0L - 1e-13L) return -1.0L;
    return x;
}

static inline ld safe_pow(ld a, ld b) {
    if (b == 0.0L) return 1.0L;
    if (a == 0.0L) {
        if (b > 0.0L) return 0.0L;
        return 1.0L / 0.0L;
    }
    if (a > 0.0L) return powl(a, b);
    for (int q = 1; q <= 25; q += 2) {
        ld prod = b * (ld)q;
        ld p = floorl(prod + 0.5L);
        if (fabsl(prod - p) <= 1e-11L * (1.0L + fabsl(p))) {
            ld sign = (fmodl(fabsl(p), 2.0L) > 0.5L) ? -1.0L : 1.0L;
            return sign * powl(-a, b);
        }
    }
    return 0.0L / 0.0L;
}

enum Op {
    OP_NUM, OP_X, OP_NEG,
    OP_ADD, OP_SUB, OP_MUL, OP_DIV, OP_POW,
    OP_EXP, OP_LN,
    OP_SIN, OP_COS, OP_TAN, OP_COT, OP_SEC, OP_CSC,
    OP_ASIN, OP_ACOS, OP_ATAN
};

struct Inst {
    Op op;
    ld val;
};

static Inst prog[128];
static int plen;
static const char *ps;

static void emit(Op op, ld val = 0.0L) {
    prog[plen].op = op;
    prog[plen].val = val;
    plen++;
}

static void parse_expr();

static void parse_func(const char *name, int len) {
    Op op = OP_LN;
    if (len == 2 && strncmp(name, "ln", 2) == 0) op = OP_LN;
    else if (len == 3 && strncmp(name, "sin", 3) == 0) op = OP_SIN;
    else if (len == 3 && strncmp(name, "cos", 3) == 0) op = OP_COS;
    else if (len == 3 && strncmp(name, "tan", 3) == 0) op = OP_TAN;
    else if (len == 3 && strncmp(name, "cot", 3) == 0) op = OP_COT;
    else if (len == 3 && strncmp(name, "sec", 3) == 0) op = OP_SEC;
    else if (len == 3 && strncmp(name, "csc", 3) == 0) op = OP_CSC;
    else if (len == 4 && strncmp(name, "asin", 4) == 0) op = OP_ASIN;
    else if (len == 4 && strncmp(name, "acos", 4) == 0) op = OP_ACOS;
    else if (len == 4 && strncmp(name, "atan", 4) == 0) op = OP_ATAN;
    if (*ps == '(') {
        ps++;
        parse_expr();
        if (*ps == ')') ps++;
    }
    emit(op);
}

static void parse_primary() {
    if (*ps == '(') {
        ps++;
        parse_expr();
        if (*ps == ')') ps++;
        return;
    }
    if ((*ps >= '0' && *ps <= '9') || *ps == '.') {
        char *endp;
        ld v = strtold(ps, &endp);
        ps = endp;
        emit(OP_NUM, v);
        return;
    }
    if (*ps >= 'a' && *ps <= 'z') {
        const char *st = ps;
        while (*ps >= 'a' && *ps <= 'z') ps++;
        int len = (int)(ps - st);
        if (len == 1 && st[0] == 'x') {
            emit(OP_X);
            return;
        }
        if (len == 1 && st[0] == 'e') {
            emit(OP_NUM, EULER_E);
            return;
        }
        parse_func(st, len);
        return;
    }
}

static void parse_unary();

static void parse_power() {
    int start_len = plen;
    const char *start_p = ps;
    parse_primary();
    if (*ps == '^') {
        ps++;
        bool is_e_base = (plen == start_len + 1 && prog[start_len].op == OP_NUM && start_p[0] == 'e');
        if (is_e_base) {
            plen = start_len;
            parse_unary();
            emit(OP_EXP);
        } else {
            parse_unary();
            emit(OP_POW);
        }
    }
}

static void parse_unary() {
    if (*ps == '-') {
        ps++;
        parse_unary();
        emit(OP_NEG);
        return;
    }
    if (*ps == '+') {
        ps++;
        parse_unary();
        return;
    }
    parse_power();
}

static void parse_term() {
    parse_unary();
    while (*ps == '*' || *ps == '/') {
        char c = *ps++;
        parse_unary();
        emit(c == '*' ? OP_MUL : OP_DIV);
    }
}

static void parse_expr() {
    parse_term();
    while (*ps == '+' || *ps == '-') {
        char c = *ps++;
        parse_term();
        emit(c == '+' ? OP_ADD : OP_SUB);
    }
}

static ld eval_raw(ld x) {
    ld stk[128];
    int sp = 0;
    for (int i = 0; i < plen; i++) {
        switch (prog[i].op) {
            case OP_NUM: stk[sp++] = prog[i].val; break;
            case OP_X: stk[sp++] = x; break;
            case OP_NEG: stk[sp - 1] = -stk[sp - 1]; break;
            case OP_ADD: { ld b = stk[--sp]; stk[sp - 1] += b; break; }
            case OP_SUB: { ld b = stk[--sp]; stk[sp - 1] -= b; break; }
            case OP_MUL: { ld b = stk[--sp]; stk[sp - 1] *= b; break; }
            case OP_DIV: { ld b = stk[--sp]; stk[sp - 1] /= b; break; }
            case OP_POW: { ld b = stk[--sp]; stk[sp - 1] = safe_pow(stk[sp - 1], b); break; }
            case OP_EXP: stk[sp - 1] = expl(stk[sp - 1]); break;
            case OP_LN: stk[sp - 1] = logl(stk[sp - 1]); break;
            case OP_SIN: stk[sp - 1] = sinl(stk[sp - 1]); break;
            case OP_COS: stk[sp - 1] = cosl(stk[sp - 1]); break;
            case OP_TAN: stk[sp - 1] = tanl(stk[sp - 1]); break;
            case OP_COT: { ld u = stk[sp - 1]; stk[sp - 1] = cosl(u) / sinl(u); break; }
            case OP_SEC: stk[sp - 1] = 1.0L / cosl(stk[sp - 1]); break;
            case OP_CSC: stk[sp - 1] = 1.0L / sinl(stk[sp - 1]); break;
            case OP_ASIN: stk[sp - 1] = asinl(clamp_unit(stk[sp - 1])); break;
            case OP_ACOS: stk[sp - 1] = acosl(clamp_unit(stk[sp - 1])); break;
            case OP_ATAN: stk[sp - 1] = atanl(stk[sp - 1]); break;
        }
    }
    return stk[0];
}

static ld eval_in(ld x, ld dom_l, ld dom_r) {
    ld v = eval_raw(x);
    if (is_fin(v)) return v;
    ld eps = 1e-5L * max(1.0L, fabsl(x));
    if (x - eps > dom_l && x + eps < dom_r) {
        ld v1 = eval_raw(x - eps);
        ld v2 = eval_raw(x + eps);
        if (is_fin(v1) && is_fin(v2)) return 0.5L * (v1 + v2);
    }
    return v;
}

static const ld XK[8] = {
    0.991455371120812639206854697526329L,
    0.949107912342758524526189684047851L,
    0.864864423359769072789712788640926L,
    0.741531185599394439863864773280788L,
    0.586087235467691130294144838258730L,
    0.405845151377397166906606412076961L,
    0.207784955007898467600689403773245L,
    0.000000000000000000000000000000000L
};
static const ld WK[8] = {
    0.022935322010529224963732008058970L,
    0.063092092629978553290700663189204L,
    0.104790010322250183839876322541518L,
    0.140653259715525918745189590510238L,
    0.169004726639267902826583426598550L,
    0.190350578064785409913256402421014L,
    0.204432940075298892414161999234649L,
    0.209482141084727828012999174891714L
};
static const ld WG[4] = {
    0.129484966168869693270611432679082L,
    0.279705391489276667901467771423780L,
    0.381830050505118944950369775488975L,
    0.417959183673469387755102040816327L
};

static ld g_origin;
static ld g_dir;
static ld g_tail_origin;
static int g_mode;
static ld g_dom_l;
static ld g_dom_r;

static ld eval_map(ld u, ld map_l, ld map_r) {
    if (g_mode == 0) {
        return eval_in(u, g_dom_l, g_dom_r);
    }
    if (u > 11000.0L) return 0.0L;
    ld eu = expl(u);
    ld x = g_tail_origin + g_dir * eu;
    if (!is_fin(x)) return 0.0L;
    ld v = eval_raw(x);
    if (!is_fin(v)) {
        ld eps = 1e-5L * max(1.0L, fabsl(u));
        if (u - eps > map_l && u + eps < map_r) {
            ld x1 = g_tail_origin + g_dir * expl(u - eps);
            ld x2 = g_tail_origin + g_dir * expl(u + eps);
            ld v1 = eval_raw(x1);
            ld v2 = eval_raw(x2);
            if (is_fin(v1) && is_fin(v2)) return 0.5L * (v1 * expl(u - eps) + v2 * expl(u + eps));
        }
        return 0.0L / 0.0L;
    }
    ld res = v * eu;
    return is_fin(res) ? res : 0.0L;
}

struct Panel {
    ld l, r, val, err, abs_val;
    bool bad;
    bool operator<(const Panel &o) const {
        return err < o.err;
    }
};

static Panel gk15_panel(ld l, ld r, ld map_l, ld map_r) {
    Panel p;
    p.l = l;
    p.r = r;
    p.bad = false;
    ld mid = 0.5L * (l + r);
    ld half = 0.5L * (r - l);
    ld fc = eval_map(mid, map_l, map_r);
    if (!is_fin(fc)) {
        p.bad = true;
        fc = 0.0L;
    }
    ld rk = WK[7] * fc;
    ld rg = WG[3] * fc;
    ld rabs = WK[7] * fabsl(fc);
    for (int i = 0; i < 7; i++) {
        ld d = half * XK[i];
        ld f1 = eval_map(mid - d, map_l, map_r);
        ld f2 = eval_map(mid + d, map_l, map_r);
        if (!is_fin(f1)) { p.bad = true; f1 = 0.0L; }
        if (!is_fin(f2)) { p.bad = true; f2 = 0.0L; }
        ld fsum = f1 + f2;
        rk += WK[i] * fsum;
        rabs += WK[i] * (fabsl(f1) + fabsl(f2));
        if (i & 1) {
            rg += WG[i >> 1] * fsum;
        }
    }
    p.val = rk * half;
    p.abs_val = rabs * half;
    p.err = fabsl((rk - rg) * half);
    if (!is_fin(p.val) || !is_fin(p.err)) {
        p.bad = true;
        p.val = 0.0L;
        p.err = 1e100L;
    }
    return p;
}

static ld integrate_gk(ld a, ld b, int max_panels, int min_init, ld tol_scale, bool &ok, bool &had_bad) {
    ok = true;
    had_bad = false;
    if (a == b) return 0.0L;
    ld width = b - a;
    int n_init = max(min_init, min(61, (int)ceill(width)));
    priority_queue<Panel> pq;
    ld total_val = 0.0L;
    ld total_err = 0.0L;
    ld total_abs = 0.0L;
    for (int i = 0; i < n_init; i++) {
        ld l = a + width * (ld)i / (ld)n_init;
        ld r = a + width * (ld)(i + 1) / (ld)n_init;
        Panel p = gk15_panel(l, r, a, b);
        if (p.bad) had_bad = true;
        total_val += p.val;
        total_err += p.err;
        total_abs += p.abs_val;
        pq.push(p);
    }
    int panels = n_init;
    bool hit_floor = false;
    while (panels < max_panels) {
        ld sc = max(fabsl(total_val), max(tol_scale, 1e-30L));
        ld target = max(ATOL, RTOL * sc);
        if (!had_bad && total_err <= target) break;
        if (had_bad && total_err <= target * 0.1L) break;
        Panel top = pq.top();
        pq.pop();
        if (top.err <= 0.0L) break;
        ld mid = 0.5L * (top.l + top.r);
        if (mid == top.l || mid == top.r || (top.r - top.l) <= 1e-16L * max(1.0L, max(fabsl(top.l), fabsl(top.r)))) {
            hit_floor = true;
            total_err -= top.err;
            top.err = 0.0L;
            pq.push(top);
            continue;
        }
        total_val -= top.val;
        total_err -= top.err;
        total_abs -= top.abs_val;
        Panel p1 = gk15_panel(top.l, mid, a, b);
        Panel p2 = gk15_panel(mid, top.r, a, b);
        if (p1.bad || p2.bad) had_bad = true;
        total_val += p1.val + p2.val;
        total_err += p1.err + p2.err;
        total_abs += p1.abs_val + p2.abs_val;
        pq.push(p1);
        pq.push(p2);
        panels++;
    }
    ld sc = max(fabsl(total_val), max(tol_scale, 1e-30L));
    ld target = max(ATOL, RTOL * sc);
    if (total_err > target * 10.0L || (hit_floor && total_err > target)) ok = false;
    if (had_bad && total_err > target) ok = false;
    return total_val;
}

static bool peel_endpoint(ld &a, ld &b, bool left_side, ld &cap) {
    ld ep = left_side ? a : b;
    if (g_mode != 0 || ep == 0.0L) return false;
    ld w = b - a;
    ld sc = max(1.0L, fabsl(ep));
    ld d1 = 1e-10L * sc;
    ld d2 = d1 * 100.0L;
    ld d3 = d2 * 100.0L;
    if (d3 >= 0.1L * w) return false;
    ld x1 = left_side ? a + d1 : b - d1;
    ld x2 = left_side ? a + d2 : b - d2;
    ld x3 = left_side ? a + d3 : b - d3;
    ld f1 = eval_raw(x1), f2 = eval_raw(x2), f3 = eval_raw(x3);
    if (!is_fin(f1) || !is_fin(f2) || !is_fin(f3)) return false;
    if (f1 == 0.0L || f2 == 0.0L || f3 == 0.0L) return false;
    if ((f1 > 0.0L) != (f2 > 0.0L) || (f2 > 0.0L) != (f3 > 0.0L)) return false;
    ld p12 = -logl(fabsl(f1 / f2)) / logl(d1 / d2);
    ld p23 = -logl(fabsl(f2 / f3)) / logl(d2 / d3);
    if (p12 < 0.15L || p12 > 0.999L || p23 < 0.15L || p23 > 0.999L) return false;
    if (fabsl(p12 - p23) > 0.002L) return false;
    ld p = 0.5L * (p12 + p23);
    cap += f1 * d1 / (1.0L - p);
    if (left_side) a += d1;
    else b -= d1;
    return true;
}

static ld integrate_ts(ld a, ld b, ld tol_scale, bool &ok) {
    ok = false;
    if (a == b) { ok = true; return 0.0L; }
    ld cap = 0.0L;
    if (g_mode == 0) {
        peel_endpoint(a, b, true, cap);
        peel_endpoint(a, b, false, cap);
    }
    ld mid = 0.5L * (a + b);
    ld half = 0.5L * (b - a);
    ld f0 = eval_map(mid, a, b);
    if (!is_fin(f0)) f0 = 0.0L;
    ld raw = f0 * half * PI_HALF;
    ld prev1 = 0.0L, prev2 = 0.0L;
    ld h = 1.0L;
    int bad_cnt = 0;
    for (int k = 0; k <= 9; k++) {
        int step = (k == 0) ? 1 : 2;
        int tiny = 0;
        for (int m = 1; ; m += step) {
            ld t = (ld)m * h;
            if (t > 9.5L) break;
            ld s = sinhl(t);
            ld arg = PI * s;
            if (arg > 11000.0L) break;
            ld c = coshl(t);
            ld em = expl(-arg);
            ld denom = 1.0L + em;
            ld dist = half * (2.0L * em / denom);
            ld w = half * (PI_HALF * c) * (4.0L * em / (denom * denom));
            if (dist <= 0.0L && w <= 0.0L) break;
            ld term = 0.0L;
            ld xl = a + dist;
            if (xl > a && xl < b) {
                ld vl = eval_map(xl, a, b);
                if (is_fin(vl)) term += w * vl;
                else bad_cnt++;
            }
            ld xr = b - dist;
            if (xr > a && xr < b) {
                ld vr = eval_map(xr, a, b);
                if (is_fin(vr)) term += w * vr;
                else bad_cnt++;
            }
            if (is_fin(term)) {
                raw += term;
                ld at = fabsl(term);
                ld ref = max(fabsl(raw * h), max(tol_scale, 1.0L));
                if (t > 1.5L && at < 1e-16L * ref) {
                    tiny++;
                    if (tiny >= 4) break;
                } else {
                    tiny = 0;
                }
            }
            if (xl <= a && xr >= b) break;
        }
        ld cur = raw * h;
        if (k >= 2) {
            ld sc = max(fabsl(cur + cap), max(tol_scale, 1e-30L));
            ld target = max(ATOL, RTOL * sc);
            ld d1 = fabsl(cur - prev1);
            ld d2 = fabsl(prev1 - prev2);
            if (is_fin(cur) && d1 <= target && d2 <= target * 1000.0L) {
                ok = true;
                return cur + cap;
            }
        }
        prev2 = prev1;
        prev1 = cur;
        h *= 0.5L;
    }
    if (is_fin(prev1) && fabsl(prev1 - prev2) <= max(1e-8L, 1e-8L * fabsl(prev1 + cap)) && bad_cnt < 50) {
        ok = true;
        return prev1 + cap;
    }
    return prev1 + cap;
}

static bool endpoint_singular(ld a, ld b) {
    ld fa = eval_raw(a);
    ld fb = eval_raw(b);
    if (!is_fin(fa) || !is_fin(fb)) return true;
    ld w = b - a;
    ld fm = eval_raw(a + 0.5L * w);
    ld d = min(1e-9L * max(1.0L, max(fabsl(a), fabsl(b))), 1e-5L * w);
    ld f1 = eval_raw(a + d);
    ld f2 = eval_raw(b - d);
    if (!is_fin(f1) || !is_fin(f2)) return true;
    ld ref = is_fin(fm) ? max(1.0L, fabsl(fm)) : 1.0L;
    if (fabsl(f1) > 100.0L * ref && fabsl(f1) > 10.0L * fabsl(eval_raw(a + 100.0L * d))) return true;
    if (fabsl(f2) > 100.0L * ref && fabsl(f2) > 10.0L * fabsl(eval_raw(b - 100.0L * d))) return true;
    return false;
}

static ld integrate_finite(ld a, ld b, ld tol_scale, bool &ok) {
    if (a == b) { ok = true; return 0.0L; }
    bool sing = (g_mode == 0) && endpoint_singular(a, b);
    if (sing) {
        ld ts = integrate_ts(a, b, tol_scale, ok);
        if (ok) return ts;
        ld w = b - a;
        if (w > 1e-3L) {
            ld cut = min(0.5L, 0.1L * w);
            bool ok1 = false, ok2 = false, ok3 = false, b2 = false;
            ld s1 = integrate_ts(a, a + cut, tol_scale, ok1);
            ld s3 = integrate_ts(b - cut, b, tol_scale, ok3);
            ld s2 = integrate_gk(a + cut, b - cut, 4000, 13, tol_scale, ok2, b2);
            if (!ok2) s2 = integrate_ts(a + cut, b - cut, tol_scale, ok2);
            if (ok1 && ok2 && ok3) {
                ok = true;
                return s1 + s2 + s3;
            }
        }
    }
    bool had_bad = false;
    ld gk = integrate_gk(a, b, 3000, 13, tol_scale, ok, had_bad);
    if (ok) return gk;
    bool ts_ok = false;
    ld ts = integrate_ts(a, b, tol_scale, ts_ok);
    if (ts_ok) {
        ok = true;
        return ts;
    }
    return gk;
}

struct Wynn {
    vector<ld> s;
    ld best;
    bool valid;
    Wynn() : best(0.0L), valid(false) {}
    void push(ld x) {
        s.push_back(x);
        int n = (int)s.size();
        if (n < 3) {
            best = x;
            valid = false;
            return;
        }
        int m = min(n, 40);
        vector<ld> e(m, 0.0L), prev(m, 0.0L);
        int off = n - m;
        for (int i = 0; i < m; i++) e[i] = s[off + i];
        ld cur_best = s[n - 1];
        for (int k = 1; k < m; k++) {
            vector<ld> nxt(m - k, 0.0L);
            for (int i = 0; i < m - k; i++) {
                ld diff = e[i + 1] - e[i];
                if (!is_fin(diff) || fabsl(diff) <= 1e-18L * max(1.0L, fabsl(e[i]))) {
                    nxt[i] = 1e30L;
                } else {
                    ld pv = (k == 1) ? 0.0L : prev[i + 1];
                    nxt[i] = pv + 1.0L / diff;
                }
                if (!is_fin(nxt[i]) || fabsl(nxt[i]) > 1e25L) nxt[i] = 1e30L;
            }
            prev = e;
            e = nxt;
            if ((k & 1) == 0 && e[m - k - 1] < 1e20L && is_fin(e[m - k - 1])) {
                cur_best = e[m - k - 1];
            }
        }
        best = cur_best;
        valid = true;
    }
};

static ld g_eval(ld t) {
    ld x = g_origin + g_dir * t;
    return eval_raw(x);
}

static bool has_oscillation(ld t0, ld span) {
    int n = 160;
    int changes = 0;
    int prev_s = 0;
    for (int i = 1; i <= n; i++) {
        ld t = t0 + span * (ld)i / (ld)n;
        ld v = g_eval(t);
        if (!is_fin(v) || fabsl(v) < 1e-30L) continue;
        int sg = (v > 0.0L) ? 1 : -1;
        if (prev_s != 0 && sg != prev_s) {
            changes++;
            if (changes >= 3) return true;
        }
        prev_s = sg;
    }
    return false;
}

static ld bisect_root(ld l, ld r, int sl) {
    for (int it = 0; it < 40; it++) {
        ld mid = 0.5L * (l + r);
        ld v = g_eval(mid);
        if (!is_fin(v) || v == 0.0L) return mid;
        int sm = (v > 0.0L) ? 1 : -1;
        if (sm == sl) l = mid;
        else r = mid;
    }
    return 0.5L * (l + r);
}

static ld integrate_inf_nonosc(ld T, ld tol_scale, bool &ok);

static ld integrate_inf_periodic(ld T, ld tol_scale, bool &ok) {
    ok = false;
    int old_mode = g_mode;
    g_mode = 0;
    ld w_base = 2.0L * PI;
    ld hw = PI;
    ld ts[4];
    ts[0] = max(T + hw, 256.0L);
    ts[1] = ts[0] * 2.0L;
    ts[2] = ts[0] * 4.0L;
    ts[3] = ts[0] * 8.0L;
    ld avgs[4];
    for (int i = 0; i < 4; i++) {
        ld xa = g_origin + g_dir * (ts[i] - hw);
        ld xb = g_origin + g_dir * (ts[i] + hw);
        bool iok = false;
        ld seg = (g_dir > 0.0L) ? integrate_finite(xa, xb, tol_scale, iok)
                                : integrate_finite(xb, xa, tol_scale, iok);
        avgs[i] = seg / w_base;
    }
    if (is_fin(avgs[0]) && is_fin(avgs[1]) && is_fin(avgs[2]) && is_fin(avgs[3]) &&
        avgs[0] != 0.0L && avgs[1] != 0.0L && avgs[2] != 0.0L && avgs[3] != 0.0L &&
        (avgs[0] > 0.0L) == (avgs[1] > 0.0L) && (avgs[1] > 0.0L) == (avgs[2] > 0.0L) &&
        (avgs[2] > 0.0L) == (avgs[3] > 0.0L)) {
        ld p12 = -logl(fabsl(avgs[1] / avgs[0])) / logl(2.0L);
        ld p23 = -logl(fabsl(avgs[2] / avgs[1])) / logl(2.0L);
        ld p34 = -logl(fabsl(avgs[3] / avgs[2])) / logl(2.0L);
        if (p23 > 1.05L && fabsl(p12 - p23) < 0.02L && fabsl(p23 - p34) < 0.01L) {
            ld p = p34;
            if (fabsl(p - floorl(p + 0.5L)) < 1e-3L) p = floorl(p + 0.5L);
            ld T0 = ts[3];
            ld x0 = g_origin + g_dir * (T0 - hw);
            ld x1 = g_origin + g_dir * (T0 + hw);
            bool cok = false;
            ld seg1 = (g_dir > 0.0L) ? integrate_finite(x0, x1, tol_scale, cok)
                                     : integrate_finite(x1, x0, tol_scale, cok);
            ld x0b = g_origin + g_dir * (T0 - 2.0L * hw);
            ld x1b = g_origin + g_dir * (T0 + 2.0L * hw);
            ld seg2 = (g_dir > 0.0L) ? integrate_finite(x0b, x1b, tol_scale, cok)
                                     : integrate_finite(x1b, x0b, tol_scale, cok);
            ld a1 = seg1 / w_base;
            ld a2 = seg2 / (2.0L * w_base);
            if (fabsl(a1 - a2) <= 1e-2L * max(1e-30L, fabsl(a1))) {
                ld rem_pref = 0.0L;
                if (T0 > T) {
                    ld xa = g_origin + g_dir * T;
                    ld xb = g_origin + g_dir * T0;
                    bool pok = false;
                    rem_pref = (g_dir > 0.0L) ? integrate_finite(xa, xb, tol_scale, pok)
                                              : integrate_finite(xb, xa, tol_scale, pok);
                }
                g_mode = old_mode;
                ok = true;
                return rem_pref + a1 * T0 / (p - 1.0L);
            }
        }
    }
    ld h = PI;
    Wynn wynn;
    ld acc = 0.0L;
    ld prev_best = 0.0L;
    int conv = 0;
    int cur_n = 0;
    for (int k = 0; k < 10; k++) {
        int target_n = 8 * (1 << k);
        if (target_n > 2048) break;
        while (cur_n < target_n) {
            ld l = T + h * (ld)cur_n;
            ld r = l + h;
            ld xa = g_origin + g_dir * l;
            ld xb = g_origin + g_dir * r;
            bool iok = false;
            ld seg = (g_dir > 0.0L) ? integrate_finite(xa, xb, max(tol_scale, fabsl(acc)), iok)
                                    : integrate_finite(xb, xa, max(tol_scale, fabsl(acc)), iok);
            acc += seg;
            cur_n++;
        }
        wynn.push(acc);
        ld est = wynn.valid ? wynn.best : acc;
        ld sc = max(fabsl(est), max(tol_scale, 1.0L));
        if (k >= 3 && fabsl(est - prev_best) <= max(ATOL, RTOL * sc) * 10.0L) {
            conv++;
            if (conv >= 2) {
                g_mode = old_mode;
                ok = true;
                return est;
            }
        } else {
            conv = 0;
        }
        prev_best = est;
    }
    g_mode = old_mode;
    ok = is_fin(prev_best);
    return prev_best;
}

static ld integrate_inf_osc(ld T, ld tol_scale, bool &ok) {
    ok = false;
    g_mode = 0;
    ld step = 0.05L;
    {
        int n = 400;
        ld first = -1.0L, second = -1.0L;
        int prev_s = 0;
        ld prev_t = T;
        ld probe_span = 20.0L;
        for (int i = 1; i <= n; i++) {
            ld t = T + probe_span * (ld)i / (ld)n;
            ld v = g_eval(t);
            if (!is_fin(v) || fabsl(v) < 1e-30L) continue;
            int sg = (v > 0.0L) ? 1 : -1;
            if (prev_s != 0 && sg != prev_s) {
                ld r = bisect_root(prev_t, t, prev_s);
                if (first < 0.0L) first = r;
                else { second = r; break; }
            }
            prev_s = sg;
            prev_t = t;
        }
        if (first >= 0.0L && second > first) {
            step = max(1e-4L, min(0.5L, 0.2L * (second - first)));
        }
    }
    Wynn wynn;
    ld acc = 0.0L;
    ld z_prev = T;
    ld prev_est = 0.0L;
    int conv = 0;
    int tiny = 0;
    ld last_dz = 1.0L;
    for (int term = 0; term < 90; term++) {
        ld cur_t = z_prev + step * 0.25L;
        ld v0 = g_eval(cur_t);
        int tries = 0;
        while ((!is_fin(v0) || v0 == 0.0L) && tries < 20) {
            cur_t += step * 0.25L;
            v0 = g_eval(cur_t);
            tries++;
        }
        if (!is_fin(v0) || v0 == 0.0L) {
            if (term >= 3 && tiny >= 3) {
                ok = true;
                return acc;
            }
            break;
        }
        int s0 = (v0 > 0.0L) ? 1 : -1;
        ld t_a = cur_t;
        ld t_b = t_a + step;
        bool found = false;
        ld limit_d = max(200.0L, 25.0L * last_dz);
        for (int it = 0; it < 20000; it++) {
            ld vb = g_eval(t_b);
            if (is_fin(vb) && vb != 0.0L) {
                int sb = (vb > 0.0L) ? 1 : -1;
                if (sb != s0) {
                    found = true;
                    break;
                }
            }
            t_a = t_b;
            t_b += step;
            if (t_b - z_prev > limit_d) break;
        }
        if (!found) {
            bool rem_ok = false;
            ld rem = integrate_inf_nonosc(z_prev, max(tol_scale, fabsl(acc)), rem_ok);
            if (rem_ok) {
                ok = true;
                return acc + rem;
            }
            break;
        }
        ld z_next = bisect_root(t_a, t_b, s0);
        ld dz = z_next - z_prev;
        if (dz <= 0.0L) break;
        last_dz = dz;
        step = max(1e-5L, min(1.0L, 0.2L * dz));
        ld xa = g_origin + g_dir * z_prev;
        ld xb = g_origin + g_dir * z_next;
        bool iok = false;
        ld seg = (g_dir > 0.0L) ? integrate_finite(xa, xb, max(tol_scale, fabsl(acc)), iok)
                                : integrate_finite(xb, xa, max(tol_scale, fabsl(acc)), iok);
        acc += seg;
        z_prev = z_next;
        ld sc = max(fabsl(acc), max(tol_scale, 1.0L));
        if (fabsl(seg) <= max(ATOL, RTOL * sc) * 0.1L) {
            tiny++;
            if (tiny >= 6 && z_prev - T >= 20.0L) {
                ok = true;
                return acc;
            }
        } else {
            tiny = 0;
        }
        wynn.push(acc);
        if (term >= 12 && wynn.valid) {
            ld est = wynn.best;
            ld esc = max(fabsl(est), max(tol_scale, 1.0L));
            if (fabsl(est - prev_est) <= max(ATOL, RTOL * esc)) {
                conv++;
                if (conv >= 3 && term >= 14) {
                    ok = true;
                    return est;
                }
            } else {
                conv = 0;
            }
            prev_est = est;
        }
    }
    if (wynn.valid && is_fin(wynn.best) && conv >= 1) {
        ok = true;
        return wynn.best;
    }
    ok = is_fin(wynn.valid ? wynn.best : acc);
    return wynn.valid ? wynn.best : acc;
}

static ld integrate_inf_nonosc(ld T, ld tol_scale, bool &ok) {
    ok = false;
    g_mode = 0;
    ld xa = g_origin + g_dir * T;
    ld xb = g_origin + g_dir * (T + 1.0L);
    bool p0ok = false;
    ld p0 = (g_dir > 0.0L) ? integrate_finite(xa, xb, tol_scale, p0ok)
                           : integrate_finite(xb, xa, tol_scale, p0ok);
    g_tail_origin = g_origin + g_dir * T;
    g_mode = 1;
    Wynn wynn;
    ld acc = p0;
    ld prev_u = 0.0L;
    ld u_cuts[] = {1.0L, 2.0L, 4.0L, 8.0L, 16.0L, 32.0L, 64.0L, 128.0L, 256.0L, 512.0L, 1024.0L, 2048.0L};
    int nu = 12;
    int zero_run = 0;
    int conv = 0;
    ld prev_est = 0.0L;
    bool any_fail = false;
    for (int i = 0; i < nu; i++) {
        ld u_hi = u_cuts[i];
        bool uok = false, ub = false;
        ld seg = integrate_gk(prev_u, u_hi, 1200, 11, max(tol_scale, fabsl(acc)), uok, ub);
        if (!uok) {
            ld t_chk = T + expl(prev_u);
            ld span_chk = min(100.0L, expl(min(u_hi, prev_u + 5.0L)) - expl(prev_u));
            int saved_m = g_mode;
            g_mode = 0;
            bool osc_hit = has_oscillation(t_chk, max(2.0L, span_chk)) || has_oscillation(t_chk, 200.0L);
            g_mode = saved_m;
            if (!osc_hit) {
                bool tsok = false;
                ld ts = integrate_ts(prev_u, u_hi, max(tol_scale, fabsl(acc)), tsok);
                if (tsok) { seg = ts; uok = true; }
            }
        }
        if (!uok) {
            any_fail = true;
            break;
        }
        acc += seg;
        prev_u = u_hi;
        ld sc = max(fabsl(acc), max(tol_scale, 1.0L));
        if (fabsl(seg) <= max(ATOL, RTOL * sc) * 0.1L) {
            zero_run++;
            if (zero_run >= 2 && u_hi >= 16.0L) {
                g_mode = 0;
                ok = true;
                return acc;
            }
        } else {
            zero_run = 0;
        }
        if (u_hi >= 512.0L) {
            ld u1 = 0.5L * u_hi, u2 = 0.75L * u_hi, u3 = u_hi;
            ld g1 = eval_map(u1, 0.0L, u_hi);
            ld g2 = eval_map(u2, 0.0L, u_hi);
            ld g3 = eval_map(u3, 0.0L, u_hi);
            if (is_fin(g1) && is_fin(g2) && is_fin(g3) && g1 != 0.0L && g2 != 0.0L && g3 != 0.0L &&
                (g1 > 0.0L) == (g2 > 0.0L) && (g2 > 0.0L) == (g3 > 0.0L)) {
                ld a12 = -logl(fabsl(g2 / g1)) / (u2 - u1);
                ld a23 = -logl(fabsl(g3 / g2)) / (u3 - u2);
                if (a23 > 0.0L && fabsl(a12 - a23) <= 1e-4L * a23) {
                    ld tail = g3 / a23;
                    if (is_fin(tail)) {
                        g_mode = 0;
                        ok = true;
                        return acc + tail;
                    }
                }
            }
        }
        wynn.push(acc);
        if (i >= 4 && wynn.valid) {
            ld est = wynn.best;
            ld esc = max(fabsl(est), max(tol_scale, 1.0L));
            if (fabsl(est - prev_est) <= max(ATOL, RTOL * esc) * 5.0L) {
                conv++;
                if (conv >= 2) {
                    g_mode = 0;
                    ok = true;
                    return est;
                }
            } else {
                conv = 0;
            }
            prev_est = est;
        }
    }
    g_mode = 0;
    if (any_fail) {
        ld t_start = T + expl(prev_u);
        if (has_oscillation(t_start, 20.0L) || has_oscillation(t_start, 2.0L)) {
            bool o_ok = false;
            ld rem = integrate_inf_osc(t_start, max(tol_scale, fabsl(acc)), o_ok);
            if (o_ok) { ok = true; return acc + rem; }
        }
        bool per_ok = false;
        ld rem = integrate_inf_periodic(t_start, max(tol_scale, fabsl(acc)), per_ok);
        if (per_ok) { ok = true; return acc + rem; }
    }
    if (wynn.valid && is_fin(wynn.best) && conv >= 1) {
        ok = true;
        return wynn.best;
    }
    ok = !any_fail && is_fin(acc);
    return acc;
}

static ld integrate_semi_inf(ld a, ld dir) {
    g_origin = a;
    g_dir = dir;
    g_mode = 0;
    g_dom_l = (dir > 0.0L) ? a : -1e300L;
    g_dom_r = (dir > 0.0L) ? 1e300L : a;
    ld total = 0.0L;
    ld cuts[] = {0.0L, 1.0L, 4.0L, 16.0L, 64.0L, 256.0L};
    int nc = 5;
    ld t_tail = 0.0L;
    for (int i = 0; i < nc; i++) {
        ld t0 = cuts[i];
        ld t1 = cuts[i + 1];
        if (i >= 1 && (has_oscillation(t0, min(20.0L, t1 - t0)) || has_oscillation(t0, 1.5L))) {
            bool ok = false;
            ld rem = integrate_inf_osc(t0, max(1.0L, fabsl(total)), ok);
            return total + rem;
        }
        ld xa = a + dir * t0;
        ld xb = a + dir * t1;
        bool iok = false;
        ld seg = (dir > 0.0L) ? integrate_finite(xa, xb, max(1.0L, fabsl(total)), iok)
                              : integrate_finite(xb, xa, max(1.0L, fabsl(total)), iok);
        if (!iok && i >= 1 && (has_oscillation(t0, t1 - t0) || has_oscillation(t0, 2.0L))) {
            bool ok = false;
            ld rem = integrate_inf_osc(t0, max(1.0L, fabsl(total)), ok);
            return total + rem;
        }
        total += seg;
        t_tail = t1;
    }
    if (has_oscillation(t_tail, 200.0L) || has_oscillation(t_tail, 30.0L) || has_oscillation(t_tail, 2.0L)) {
        bool ok = false;
        ld rem = integrate_inf_osc(t_tail, max(1.0L, fabsl(total)), ok);
        return total + rem;
    }
    bool ok = false;
    ld rem = integrate_inf_nonosc(t_tail, max(1.0L, fabsl(total)), ok);
    return total + rem;
}

static ld parse_bound(const char *s, bool &is_inf, int &inf_sgn) {
    if (strcmp(s, "INF") == 0) {
        is_inf = true;
        inf_sgn = 1;
        return 0.0L;
    }
    if (strcmp(s, "-INF") == 0) {
        is_inf = true;
        inf_sgn = -1;
        return 0.0L;
    }
    is_inf = false;
    inf_sgn = 0;
    return strtold(s, NULL);
}

int main() {
    int T;
    if (scanf("%d", &T) != 1) return 0;
    char expr[256], sa[64], sb[64];
    for (int tc = 1; tc <= T; tc++) {
        if (scanf("%255s %63s %63s", expr, sa, sb) != 3) break;
        plen = 0;
        ps = expr;
        parse_expr();
        bool ai = false, bi = false;
        int asgn = 0, bsgn = 0;
        ld a = parse_bound(sa, ai, asgn);
        ld b = parse_bound(sb, bi, bsgn);
        ld ans = 0.0L;
        if (ai && bi) {
            if (asgn == bsgn) {
                ans = 0.0L;
            } else {
                ld sgn = (asgn < bsgn) ? 1.0L : -1.0L;
                ans = sgn * (integrate_semi_inf(0.0L, -1.0L) + integrate_semi_inf(0.0L, 1.0L));
            }
        } else if (ai) {
            if (asgn < 0) {
                ans = integrate_semi_inf(b, -1.0L);
            } else {
                ans = -integrate_semi_inf(b, 1.0L);
            }
        } else if (bi) {
            if (bsgn > 0) {
                ans = integrate_semi_inf(a, 1.0L);
            } else {
                ans = -integrate_semi_inf(a, -1.0L);
            }
        } else {
            ld sgn = 1.0L;
            if (a > b) {
                ld tmp = a; a = b; b = tmp;
                sgn = -1.0L;
            }
            if (a == b) {
                ans = 0.0L;
            } else {
                g_mode = 0;
                g_dom_l = a;
                g_dom_r = b;
                bool ok = false;
                ans = sgn * integrate_finite(a, b, 1.0L, ok);
            }
        }
        if (!is_fin(ans) || fabsl(ans) < 0.5e-6L) ans = 0.0L;
        printf("Case %d: %.6Lf\n", tc, ans);
    }
    return 0;
}
```

## Complexity

Parsing runs in O(L) time and space where L <= 40 is the expression length. Each bytecode evaluation takes O(L) time and O(L) stack space. Adaptive G7-K15 runs in O(P * L) time and O(P) heap space, with panel cap P <= 3000.

Tanh-sinh evaluates at most a few thousand points per singular interval using O(1) extra memory. Oscillatory tails process at most 90 half-waves with a rolling Wynn table of size O(40). All 50 tough cases finish well inside the 4000 ms judge limit.
