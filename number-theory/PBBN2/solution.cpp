#include <cmath>
#include <cstdio>
#include <cstring>
#include <stdint.h>

struct Complex {
    double r;
    double i;
};

static const int MAX_C = 4096;
static const int MAX_BITS = 12;
static const int FFT_BASE_BITS = 17;
static const int FFT_BASE = 1 << FFT_BASE_BITS;
static const int FFT_HALF = 1 << (FFT_BASE_BITS - 1);
static const int FFT_MASK = FFT_BASE - 1;
static const int MAX_DIG = 8208;
static const int XOR_WORDS = 4608;
static const int DEC_BASE = 10000;
static const int DEC_MAX_DIG = 1300;
static const int DEC_FFT_MAX = 2048;

static Complex fft_root[MAX_C * 2];
static int fft_rev[MAX_C];
static Complex dft_pow2[6][DEC_FFT_MAX];
static int pow2_len[6];
static int pow2_fft_n[6];
static int pow2_dig[6][DEC_MAX_DIG];
static char dig4_table[DEC_BASE][4];

static Complex work_a[MAX_C];
static double sq_out[MAX_C * 2];
static int64_t dig_a[MAX_DIG];
static int64_t dig_b[MAX_DIG];
static int64_t small_acc[256];
static uint32_t xor_buf[XOR_WORDS];
static uint64_t chunk_acc[512];
static uint32_t s_words[512];

static int dec_blocks[32][DEC_MAX_DIG];
static int dec_blen[32];
static int dec_tmp[DEC_MAX_DIG];
static Complex dec_fa[DEC_FFT_MAX];

static const int IN_CAP = 1 << 16;
static unsigned char in_buf[IN_CAP];
static int in_pos = 0;
static int in_len = 0;

static const int OUT_CAP = 1 << 18;
static char out_buf[OUT_CAP];
static int out_pos = 0;

static void flush_out() {
    if (out_pos > 0) {
        size_t written = fwrite(out_buf, 1, (size_t)out_pos, stdout);
        (void)written;
        out_pos = 0;
    }
}

static void write_bytes(const char *s, int n) {
    if (out_pos + n > OUT_CAP) {
        flush_out();
    }
    if (n > OUT_CAP) {
        size_t written = fwrite(s, 1, (size_t)n, stdout);
        (void)written;
        return;
    }
    memcpy(out_buf + out_pos, s, (size_t)n);
    out_pos += n;
}

static void write_char(char c) {
    if (out_pos >= OUT_CAP) {
        flush_out();
    }
    out_buf[out_pos++] = c;
}

static int next_char() {
    if (in_pos >= in_len) {
        in_len = (int)fread(in_buf, 1, (size_t)IN_CAP, stdin);
        in_pos = 0;
        if (in_len <= 0) {
            return -1;
        }
    }
    return (int)in_buf[in_pos++];
}

static int read_int(int *out) {
    int c = next_char();
    while (c >= 0 && c <= ' ') {
        c = next_char();
    }
    if (c < 0) {
        return 0;
    }
    int v = 0;
    while (c >= '0' && c <= '9') {
        v = v * 10 + (c - '0');
        c = next_char();
    }
    *out = v;
    return 1;
}

static void fft_exec(Complex *a, int n, int inv) {
    int bits = 0;
    while ((1 << bits) < n) {
        ++bits;
    }
    int shift = MAX_BITS - bits;
    for (int i = 0; i < n; ++i) {
        int j = fft_rev[i] >> shift;
        if (i < j) {
            Complex t = a[i];
            a[i] = a[j];
            a[j] = t;
        }
    }
    for (int len = 1; len < n; len <<= 1) {
        const Complex *w = fft_root + len;
        int step = len << 1;
        if (!inv) {
            for (int i = 0; i < n; i += step) {
                for (int j = 0; j < len; ++j) {
                    Complex u = a[i + j];
                    Complex v = a[i + j + len];
                    double tr = v.r * w[j].r - v.i * w[j].i;
                    double ti = v.r * w[j].i + v.i * w[j].r;
                    a[i + j].r = u.r + tr;
                    a[i + j].i = u.i + ti;
                    a[i + j + len].r = u.r - tr;
                    a[i + j + len].i = u.i - ti;
                }
            }
        } else {
            for (int i = 0; i < n; i += step) {
                for (int j = 0; j < len; ++j) {
                    Complex u = a[i + j];
                    Complex v = a[i + j + len];
                    double tr = v.r * w[j].r + v.i * w[j].i;
                    double ti = -v.r * w[j].i + v.i * w[j].r;
                    a[i + j].r = u.r + tr;
                    a[i + j].i = u.i + ti;
                    a[i + j + len].r = u.r - tr;
                    a[i + j + len].i = u.i - ti;
                }
            }
        }
    }
    if (inv) {
        double scale = 1.0 / (double)n;
        for (int i = 0; i < n; ++i) {
            a[i].r *= scale;
            a[i].i *= scale;
        }
    }
}

static void init_tables() {
    double pi = 3.1415926535897932384626433832795;
    for (int len = 1; len <= MAX_C; len <<= 1) {
        double ang = pi / (double)len;
        for (int j = 0; j < len; ++j) {
            double a = ang * (double)j;
            fft_root[len + j].r = cos(a);
            fft_root[len + j].i = sin(a);
        }
    }
    fft_rev[0] = 0;
    for (int i = 1; i < MAX_C; ++i) {
        fft_rev[i] = (fft_rev[i >> 1] >> 1) | ((i & 1) << (MAX_BITS - 1));
    }
    for (int i = 0; i < DEC_BASE; ++i) {
        dig4_table[i][0] = (char)('0' + (i / 1000));
        dig4_table[i][1] = (char)('0' + ((i / 100) % 10));
        dig4_table[i][2] = (char)('0' + ((i / 10) % 10));
        dig4_table[i][3] = (char)('0' + (i % 10));
    }
    pow2_dig[0][0] = 1;
    int len = 1;
    for (int b = 0; b < 512; ++b) {
        int carry = 0;
        for (int i = 0; i < len; ++i) {
            int v = pow2_dig[0][i] * 2 + carry;
            if (v >= DEC_BASE) {
                pow2_dig[0][i] = v - DEC_BASE;
                carry = 1;
            } else {
                pow2_dig[0][i] = v;
                carry = 0;
            }
        }
        if (carry) {
            pow2_dig[0][len++] = carry;
        }
    }
    pow2_len[0] = len;
    pow2_fft_n[0] = 0;
    for (int lv = 1; lv < 6; ++lv) {
        int plen = pow2_len[lv - 1];
        int fn = 1;
        while (fn < plen * 2) {
            fn <<= 1;
        }
        if (lv == 5) {
            int nlen = 0;
            memset(dec_tmp, 0, sizeof(dec_tmp));
            int pprev = pow2_len[lv - 1];
            for (int i = 0; i < fn; ++i) {
                dec_fa[i].r = (i < pprev) ? (double)pow2_dig[lv - 1][i] : 0.0;
                dec_fa[i].i = 0.0;
            }
            fft_exec(dec_fa, fn, 0);
            for (int i = 0; i < fn; ++i) {
                double ar = dec_fa[i].r;
                double ai = dec_fa[i].i;
                dec_fa[i].r = ar * ar - ai * ai;
                dec_fa[i].i = 2.0 * ar * ai;
            }
            fft_exec(dec_fa, fn, 1);
            int64_t carry = 0;
            int out_need = pprev * 2;
            for (int i = 0; i < out_need || carry > 0; ++i) {
                int64_t v = carry;
                if (i < fn) {
                    v += (int64_t)floor(dec_fa[i].r + 0.5);
                }
                int64_t d = v % DEC_BASE;
                carry = v / DEC_BASE;
                pow2_dig[lv][nlen++] = (int)d;
            }
            while (nlen > 1 && pow2_dig[lv][nlen - 1] == 0) {
                --nlen;
            }
            pow2_len[lv] = nlen;
            pow2_fft_n[lv] = 0;
            break;
        }
        for (int i = 0; i < fn; ++i) {
            dec_fa[i].r = (i < plen) ? (double)pow2_dig[lv - 1][i] : 0.0;
            dec_fa[i].i = 0.0;
        }
        fft_exec(dec_fa, fn, 0);
        for (int i = 0; i < fn; ++i) {
            double ar = dec_fa[i].r;
            double ai = dec_fa[i].i;
            dec_fa[i].r = ar * ar - ai * ai;
            dec_fa[i].i = 2.0 * ar * ai;
        }
        fft_exec(dec_fa, fn, 1);
        int64_t carry = 0;
        int nlen = 0;
        int out_need = plen * 2;
        for (int i = 0; i < out_need || carry > 0; ++i) {
            int64_t v = carry;
            if (i < fn) {
                v += (int64_t)floor(dec_fa[i].r + 0.5);
            }
            int64_t d = v % DEC_BASE;
            carry = v / DEC_BASE;
            pow2_dig[lv][nlen++] = (int)d;
        }
        while (nlen > 1 && pow2_dig[lv][nlen - 1] == 0) {
            --nlen;
        }
        pow2_len[lv] = nlen;
        if (lv >= 2) {
            int cfn = 1;
            while (cfn < nlen * 2) {
                cfn <<= 1;
            }
            pow2_fft_n[lv] = cfn;
            for (int i = 0; i < cfn; ++i) {
                dft_pow2[lv][i].r = (i < nlen) ? (double)pow2_dig[lv][i] : 0.0;
                dft_pow2[lv][i].i = 0.0;
            }
            fft_exec(dft_pow2[lv], cfn, 0);
        } else {
            pow2_fft_n[lv] = 0;
        }
    }
}

static void real_square_fft(const int64_t *in, int in_len, double *out, int m) {
    int n = m >> 1;
    for (int i = 0; i < n; ++i) {
        int e = i << 1;
        work_a[i].r = (e < in_len) ? (double)in[e] : 0.0;
        work_a[i].i = (e + 1 < in_len) ? (double)in[e + 1] : 0.0;
    }
    fft_exec(work_a, n, 0);
    double r0 = work_a[0].r;
    double i0 = work_a[0].i;
    double f0 = (r0 + i0) * (r0 + i0);
    double fn = (r0 - i0) * (r0 - i0);
    work_a[0].r = (f0 + fn) * 0.5;
    work_a[0].i = (f0 - fn) * 0.5;
    int h = n >> 1;
    if (h >= 1) {
        double hr = work_a[h].r;
        double hi = work_a[h].i;
        work_a[h].r = hr * hr - hi * hi;
        work_a[h].i = 2.0 * hr * hi;
    }
    const Complex *tw = fft_root + n;
    for (int k = 1; k < h; ++k) {
        int j = n - k;
        double kr = work_a[k].r;
        double ki = work_a[k].i;
        double jr = work_a[j].r;
        double ji = work_a[j].i;
        double a1r = (kr + jr) * 0.5;
        double a1i = (ki - ji) * 0.5;
        double a2r = (ki + ji) * 0.5;
        double a2i = (jr - kr) * 0.5;
        double ca = tw[k].r;
        double sa = tw[k].i;
        double t1r = a2r * ca - a2i * sa;
        double t1i = a2r * sa + a2i * ca;
        double fkr = a1r + t1r;
        double fki = a1i + t1i;
        double fjr = a1r - t1r;
        double fji = a1i - t1i;
        double skr = fkr * fkr - fki * fki;
        double ski = 2.0 * fkr * fki;
        double sjr = fjr * fjr - fji * fji;
        double sji = 2.0 * fjr * fji;
        double s1r = (skr + sjr) * 0.5;
        double s1i = (ski + sji) * 0.5;
        double s2r = (skr - sjr) * 0.5;
        double s2i = (ski - sji) * 0.5;
        double u1r = s2r * ca + s2i * sa;
        double u1i = -s2r * sa + s2i * ca;
        work_a[k].r = s1r - u1i;
        work_a[k].i = s1i + u1r;
        work_a[j].r = s1r + u1i;
        work_a[j].i = -s1i + u1r;
    }
    fft_exec(work_a, n, 1);
    for (int i = 0; i < n; ++i) {
        out[i << 1] = work_a[i].r;
        out[(i << 1) + 1] = work_a[i].i;
    }
}

static int normalize_signed(int64_t *dst, int len, int mul_a, int64_t a_val) {
    int64_t carry1 = 0;
    int64_t carry2 = 0;
    int out_len = 0;
    for (int k = 0; k < len || carry1 != 0 || carry2 != 0; ++k) {
        int64_t t = carry1;
        if (k < len) {
            t += dst[k];
        }
        int64_t u;
        if (t < 0) {
            carry1 = (t - FFT_MASK) / FFT_BASE;
            u = t - carry1 * FFT_BASE;
        } else {
            carry1 = t >> FFT_BASE_BITS;
            u = t - (carry1 << FFT_BASE_BITS);
        }
        if (mul_a) {
            int64_t t2 = u * a_val + carry2;
            int64_t q = t2 >> FFT_BASE_BITS;
            int64_t d = t2 - (q << FFT_BASE_BITS);
            if (d >= FFT_HALF) {
                d -= FFT_BASE;
                ++q;
            }
            dst[out_len++] = d;
            carry2 = q;
        } else {
            if (u >= FFT_HALF) {
                u -= FFT_BASE;
                ++carry1;
            }
            dst[out_len++] = u;
        }
    }
    while (out_len > 1 && dst[out_len - 1] == 0) {
        --out_len;
    }
    return out_len;
}

static int pow_balanced(int a_odd, int exp, int64_t *out) {
    int msb = 0;
    int tmp = exp;
    while (tmp > 1) {
        tmp >>= 1;
        ++msb;
    }
    out[0] = (int64_t)a_odd;
    int len = 1;
    for (int bit = msb - 1; bit >= 0; --bit) {
        int mul_a = (exp >> bit) & 1;
        if (len <= 96) {
            int acc_len = len * 2;
            memset(small_acc, 0, (size_t)acc_len * sizeof(int64_t));
            for (int i = 0; i < len; ++i) {
                int64_t xi = out[i];
                if (xi == 0) {
                    continue;
                }
                small_acc[i + i] += xi * xi;
                int64_t x2 = xi * 2;
                for (int j = i + 1; j < len; ++j) {
                    small_acc[i + j] += x2 * out[j];
                }
            }
            memcpy(out, small_acc, (size_t)acc_len * sizeof(int64_t));
            len = normalize_signed(out, acc_len, mul_a, (int64_t)a_odd);
        } else {
            int need = len * 2;
            int m = 1;
            while (m < need) {
                m <<= 1;
            }
            real_square_fft(out, len, sq_out, m);
            int64_t carry1 = 0;
            int64_t carry2 = 0;
            int out_len = 0;
            for (int k = 0; k < need || carry1 != 0 || carry2 != 0; ++k) {
                int64_t t = carry1;
                if (k < need) {
                    t += (int64_t)floor(sq_out[k] + 0.5);
                }
                int64_t u;
                if (t < 0) {
                    carry1 = (t - FFT_MASK) / FFT_BASE;
                    u = t - carry1 * FFT_BASE;
                } else {
                    carry1 = t >> FFT_BASE_BITS;
                    u = t - (carry1 << FFT_BASE_BITS);
                }
                if (mul_a) {
                    int64_t t2 = u * (int64_t)a_odd + carry2;
                    int64_t q = t2 >> FFT_BASE_BITS;
                    int64_t d = t2 - (q << FFT_BASE_BITS);
                    if (d >= FFT_HALF) {
                        d -= FFT_BASE;
                        ++q;
                    }
                    out[out_len++] = d;
                    carry2 = q;
                } else {
                    if (u >= FFT_HALF) {
                        u -= FFT_BASE;
                        ++carry1;
                    }
                    out[out_len++] = u;
                }
            }
            while (out_len > 1 && out[out_len - 1] == 0) {
                --out_len;
            }
            len = out_len;
        }
    }
    return len;
}

static int apply_pow_xor(int base, int exp, int64_t *buf) {
    if (base == 0) {
        if (exp == 0) {
            xor_buf[0] ^= 1U;
            return 1;
        }
        return 0;
    }
    if (base == 1 || exp == 0) {
        xor_buf[0] ^= 1U;
        return 1;
    }
    int shift_bits = 0;
    int odd = base;
    while ((odd & 1) == 0) {
        odd >>= 1;
        ++shift_bits;
    }
    int total_shift = shift_bits * exp;
    int idx = total_shift >> 5;
    int nbits = total_shift & 31;
    if (odd == 1) {
        xor_buf[idx] ^= (1U << nbits);
        return idx + 1;
    }
    int len = pow_balanced(odd, exp, buf);
    int64_t carry = 0;
    uint64_t acc = 0;
    for (int i = 0; i < len || carry != 0; ++i) {
        int64_t t = carry;
        if (i < len) {
            t += buf[i];
        }
        int64_t u;
        if (t < 0) {
            carry = (t - FFT_MASK) / FFT_BASE;
            u = t - carry * FFT_BASE;
        } else {
            carry = t >> FFT_BASE_BITS;
            u = t - (carry << FFT_BASE_BITS);
        }
        acc |= ((uint64_t)u) << nbits;
        nbits += FFT_BASE_BITS;
        if (nbits >= 32) {
            xor_buf[idx++] ^= (uint32_t)acc;
            acc >>= 32;
            nbits -= 32;
        }
    }
    if (acc != 0) {
        xor_buf[idx++] ^= (uint32_t)acc;
        acc >>= 32;
        if (acc != 0) {
            xor_buf[idx++] ^= (uint32_t)acc;
        }
    }
    return idx;
}

static int convert_block_512(const uint32_t *w, int count, int *out) {
    uint32_t tmp[16];
    int n = count;
    while (n > 0 && w[n - 1] == 0) {
        --n;
    }
    if (n == 0) {
        out[0] = 0;
        return 1;
    }
    for (int i = 0; i < n; ++i) {
        tmp[i] = w[i];
    }
    static const uint32_t DIV8 = 100000000U;
    int len = 0;
    while (n > 0) {
        uint64_t rem = 0;
        for (int i = n - 1; i >= 0; --i) {
            uint64_t cur = (rem << 32) | (uint64_t)tmp[i];
            tmp[i] = (uint32_t)(cur / (uint64_t)DIV8);
            rem = cur % (uint64_t)DIV8;
        }
        while (n > 0 && tmp[n - 1] == 0) {
            --n;
        }
        uint32_t r = (uint32_t)rem;
        out[len++] = (int)(r % 10000U);
        out[len++] = (int)(r / 10000U);
    }
    while (len > 1 && out[len - 1] == 0) {
        --len;
    }
    return len;
}

static int add_mul_pow2(int *lo, int lo_len, const int *hi, int hi_len, int lv) {
    if (hi_len == 1 && hi[0] == 0) {
        return lo_len;
    }
    const int *p = pow2_dig[lv];
    int pl = pow2_len[lv];
    int prod_len = hi_len + pl;
    if (lv < 2) {
        memset(dec_tmp, 0, (size_t)(prod_len + 2) * sizeof(int));
        for (int i = 0; i < hi_len; ++i) {
            int hv = hi[i];
            if (hv == 0) {
                continue;
            }
            int64_t carry = 0;
            for (int j = 0; j < pl; ++j) {
                int64_t v = (int64_t)dec_tmp[i + j] + (int64_t)hv * (int64_t)p[j] + carry;
                int64_t q = v / DEC_BASE;
                dec_tmp[i + j] = (int)(v - q * DEC_BASE);
                carry = q;
            }
            int pos = i + pl;
            while (carry > 0) {
                int64_t v = (int64_t)dec_tmp[pos] + carry;
                int64_t q = v / DEC_BASE;
                dec_tmp[pos] = (int)(v - q * DEC_BASE);
                carry = q;
                ++pos;
            }
        }
        int mx = (lo_len > prod_len + 2) ? lo_len : (prod_len + 2);
        int carry = 0;
        int nlen = 0;
        for (int i = 0; i < mx || carry; ++i) {
            int v = carry;
            if (i < lo_len) {
                v += lo[i];
            }
            if (i < prod_len + 2) {
                v += dec_tmp[i];
            }
            if (v >= DEC_BASE) {
                lo[nlen++] = v - DEC_BASE;
                carry = 1;
            } else {
                lo[nlen++] = v;
                carry = 0;
            }
        }
        while (nlen > 1 && lo[nlen - 1] == 0) {
            --nlen;
        }
        return nlen;
    }
    int fn = pow2_fft_n[lv];
    for (int i = 0; i < fn; ++i) {
        dec_fa[i].r = (i < hi_len) ? (double)hi[i] : 0.0;
        dec_fa[i].i = 0.0;
    }
    fft_exec(dec_fa, fn, 0);
    const Complex *fb = dft_pow2[lv];
    for (int i = 0; i < fn; ++i) {
        double ar = dec_fa[i].r;
        double ai = dec_fa[i].i;
        double br = fb[i].r;
        double bi = fb[i].i;
        dec_fa[i].r = ar * br - ai * bi;
        dec_fa[i].i = ar * bi + ai * br;
    }
    fft_exec(dec_fa, fn, 1);
    int64_t carry = 0;
    int nlen = 0;
    int mx = (lo_len > prod_len) ? lo_len : prod_len;
    for (int i = 0; i < mx || carry > 0; ++i) {
        int64_t v = carry;
        if (i < lo_len) {
            v += (int64_t)lo[i];
        }
        if (i < fn) {
            v += (int64_t)floor(dec_fa[i].r + 0.5);
        }
        int64_t q = v / DEC_BASE;
        lo[nlen++] = (int)(v - q * DEC_BASE);
        carry = q;
    }
    while (nlen > 1 && lo[nlen - 1] == 0) {
        --nlen;
    }
    return nlen;
}

static void print_decimal(const uint32_t *words, uint32_t top) {
    int nblk = 0;
    for (int b = 0; b < 32; ++b) {
        dec_blen[b] = convert_block_512(words + b * 16, 16, dec_blocks[b]);
        if (!(dec_blen[b] == 1 && dec_blocks[b][0] == 0)) {
            nblk = b + 1;
        }
    }
    int active = 32;
    if (nblk == 0 && top == 0) {
        write_bytes("0\n", 2);
        return;
    }
    for (int lv = 0; lv < 5; ++lv) {
        int next_active = active >> 1;
        for (int i = 0; i < next_active; ++i) {
            int l = i << 1;
            int r = l + 1;
            dec_blen[i] = add_mul_pow2(dec_blocks[l], dec_blen[l], dec_blocks[r], dec_blen[r], lv);
            if (i != l) {
                memcpy(dec_blocks[i], dec_blocks[l], (size_t)dec_blen[i] * sizeof(int));
            }
        }
        active = next_active;
    }
    int len = dec_blen[0];
    int *res = dec_blocks[0];
    if (top > 0) {
        int pl = pow2_len[5];
        int mx = (len > pl) ? len : pl;
        int64_t carry = 0;
        int nlen = 0;
        for (int i = 0; i < mx || carry > 0; ++i) {
            int64_t v = carry;
            if (i < len) {
                v += (int64_t)res[i];
            }
            if (i < pl) {
                v += (int64_t)top * (int64_t)pow2_dig[5][i];
            }
            int64_t q = v / DEC_BASE;
            res[nlen++] = (int)(v - q * DEC_BASE);
            carry = q;
        }
        len = nlen;
    }
    while (len > 1 && res[len - 1] == 0) {
        --len;
    }
    int lead = res[len - 1];
    char first[8];
    int fl = 0;
    if (lead == 0) {
        first[fl++] = '0';
    } else {
        char rev[8];
        int rl = 0;
        while (lead > 0) {
            rev[rl++] = (char)('0' + (lead % 10));
            lead /= 10;
        }
        while (rl > 0) {
            first[fl++] = rev[--rl];
        }
    }
    write_bytes(first, fl);
    for (int i = len - 2; i >= 0; --i) {
        write_bytes(dig4_table[res[i]], 4);
    }
    write_char('\n');
}

int main() {
    init_tables();
    int t = 0;
    if (!read_int(&t)) {
        return 0;
    }
    for (int tc = 0; tc < t; ++tc) {
        int a = 0, b = 0, c = 0, d = 0;
        if (!read_int(&a) || !read_int(&b) || !read_int(&c) || !read_int(&d)) {
            break;
        }
        if (a == c && b == d) {
            write_bytes("0\n", 2);
            continue;
        }
        int w1 = apply_pow_xor(a, b, dig_a);
        int w2 = apply_pow_xor(c, d, dig_b);
        int mw = (w1 > w2) ? w1 : w2;
        if (mw == 0) {
            write_bytes("0\n", 2);
            continue;
        }
        memset(chunk_acc, 0, sizeof(chunk_acc));
        for (int i = 0; i < mw; ++i) {
            chunk_acc[i & 511] += (uint64_t)xor_buf[i];
            xor_buf[i] = 0U;
        }
        uint64_t carry = 0;
        for (int i = 0; i < 512; ++i) {
            uint64_t v = chunk_acc[i] + carry;
            s_words[i] = (uint32_t)v;
            carry = v >> 32;
        }
        uint32_t top = (uint32_t)carry;
        print_decimal(s_words, top);
    }
    flush_out();
    return 0;
}
