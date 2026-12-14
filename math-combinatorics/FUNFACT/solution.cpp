#include <cstdio>
#include <cmath>

typedef long double ld;
typedef __float128 quad;

static const int EXACT_CASES = 19;
static const ld LN10 = logl(10.0L);
static const ld LN2PI = logl(2.0L * acosl(-1.0L));
static unsigned long long exactAnswer[EXACT_CASES + 1];

static quad quadLn2() {
  static const quad value = [] {
    quad sum = 0.0L;
    quad term = (quad)1.0L / (quad)3.0L;
    const quad square = term * term;
    for (int k = 1; k <= 159; k += 2) {
      sum += term / (quad)k;
      term *= square;
    }
    return (quad)2.0L * sum;
  }();
  return value;
}

static quad quadLog(quad x) {
  int exponent = 0;
  while (x >= (quad)2.0L) {
    x /= (quad)2.0L;
    exponent++;
  }
  while (x < (quad)1.0L) {
    x *= (quad)2.0L;
    exponent--;
  }
  const quad t = (x - (quad)1.0L) / (x + (quad)1.0L);
  const quad square = t * t;
  quad sum = 0.0L;
  quad term = t;
  for (int k = 1; k <= 75; k += 2) {
    sum += term / (quad)k;
    term *= square;
  }
  return (quad)2.0L * sum + (quad)exponent * quadLn2();
}

static quad quadLn10() {
  static const quad value = quadLog((quad)10.0L);
  return value;
}

static quad quadLog10Factorial(long long n) {
  const quad v = (quad)n;
  const quad lnN = quadLog(v);
  quad lnFact = v * lnN - v + (quad)0.5L * (LN2PI + lnN);
  const quad inv = (quad)1.0L / v;
  const quad inv2 = inv * inv;
  lnFact += inv / (quad)12.0L;
  lnFact -= inv * inv2 / (quad)360.0L;
  lnFact += inv * inv2 * inv2 / (quad)1260.0L;
  lnFact -= inv * inv2 * inv2 * inv2 / (quad)1680.0L;
  lnFact += inv * inv2 * inv2 * inv2 * inv2 / (quad)1188.0L;
  return lnFact / quadLn10();
}

static ld stirlingLog10(long long n) {
  const ld v = (ld)n;
  const ld lnN = logl(v);
  ld lnFact = v * lnN - v + 0.5L * (LN2PI + lnN);
  const ld inv = 1.0L / v;
  const ld inv2 = inv * inv;
  lnFact += inv / 12.0L;
  lnFact -= inv * inv2 / 360.0L;
  lnFact += inv * inv2 * inv2 / 1260.0L;
  lnFact -= inv * inv2 * inv2 * inv2 / 1680.0L;
  lnFact += inv * inv2 * inv2 * inv2 * inv2 / 1188.0L;
  return lnFact / LN10;
}

static void buildExact() {
  unsigned long long factorial[21];
  factorial[0] = 1;
  for (int k = 1; k <= 20; k++) factorial[k] = factorial[k - 1] * (unsigned long long)k;
  unsigned long long power = 1;
  for (int x = 1; x <= EXACT_CASES; x++) {
    power *= 10;
    unsigned long long best = 0;
    for (int k = 1; k <= 20; k++) {
      if (factorial[k] <= power - 1) best = (unsigned long long)k;
    }
    exactAnswer[x] = best;
  }
}

static long long solve(long long x) {
  if (x <= EXACT_CASES) return (long long)exactAnswer[x];
  long long lo = 20;
  long long hi = 200000000;
  while (hi - lo > 1) {
    const long long mid = lo + (hi - lo) / 2;
    if (stirlingLog10(mid) < (ld)x) lo = mid;
    else hi = mid;
  }
  const ld below = stirlingLog10(lo);
  const ld above = stirlingLog10(lo + 1);
  if ((ld)x - below < 1e-6L || above - (ld)x < 1e-6L) {
    if (quadLog10Factorial(lo) >= (quad)x) lo--;
    else if (quadLog10Factorial(lo + 1) < (quad)x) lo++;
  }
  return lo;
}

int main() {
  buildExact();
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount-- > 0) {
    long long x;
    if (std::scanf("%lld", &x) != 1) return 0;
    std::printf("%lld\n", solve(x));
  }
  return 0;
}
