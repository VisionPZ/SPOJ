#include <cstdio>

static const long double POWERS[19] = {
    1e0L, 1e1L, 1e2L, 1e3L, 1e4L, 1e5L, 1e6L, 1e7L, 1e8L, 1e9L,
    1e10L, 1e11L, 1e12L, 1e13L, 1e14L, 1e15L, 1e16L, 1e17L, 1e18L};

static char inputBuffer[1 << 16];
static int inputLength = 0;
static int inputPosition = 0;

static int nextChar() {
  if (inputPosition == inputLength) {
    inputLength = (int)std::fread(inputBuffer, 1, sizeof(inputBuffer), stdin);
    inputPosition = 0;
    if (inputLength == 0) return EOF;
  }
  return (unsigned char)inputBuffer[inputPosition++];
}

static bool readValue(long double &value) {
  int ch = nextChar();
  while (ch == ' ' || ch == '\n' || ch == '\r' || ch == '\t') ch = nextChar();
  if (ch == EOF) return false;
  int sign = 1;
  if (ch == '-') {
    sign = -1;
    ch = nextChar();
  } else if (ch == '+') {
    ch = nextChar();
  }
  long long whole = 0;
  while (ch >= '0' && ch <= '9') {
    whole = whole * 10 + (ch - '0');
    ch = nextChar();
  }
  long long fraction = 0;
  int fractionDigits = 0;
  if (ch == '.') {
    ch = nextChar();
    while (ch >= '0' && ch <= '9') {
      if (fractionDigits < 18) {
        fraction = fraction * 10 + (ch - '0');
        fractionDigits++;
      }
      ch = nextChar();
    }
  }
  int exponent = 0;
  if (ch == 'e' || ch == 'E') {
    ch = nextChar();
    int exponentSign = 1;
    if (ch == '-') {
      exponentSign = -1;
      ch = nextChar();
    } else if (ch == '+') {
      ch = nextChar();
    }
    while (ch >= '0' && ch <= '9') {
      exponent = exponent * 10 + (ch - '0');
      ch = nextChar();
    }
    exponent *= exponentSign;
  }
  long double result = (long double)whole;
  if (fractionDigits > 0) result += (long double)fraction / POWERS[fractionDigits];
  while (exponent > 0) {
    int step = exponent < 18 ? exponent : 18;
    result *= POWERS[step];
    exponent -= step;
  }
  while (exponent < 0) {
    int step = -exponent < 18 ? -exponent : 18;
    result /= POWERS[step];
    exponent += step;
  }
  value = sign > 0 ? result : -result;
  return true;
}

int main() {
  long double count;
  if (!readValue(count)) return 0;
  int pointCount = (int)count;
  long double high[16];
  long double low[16];
  for (int mask = 0; mask < 16; mask++) {
    high[mask] = -2e18L;
    low[mask] = 2e18L;
  }
  for (int index = 0; index < pointCount; index++) {
    long double values[4];
    for (int axis = 0; axis < 4; axis++) {
      if (!readValue(values[axis])) return 0;
    }
    for (int mask = 0; mask < 16; mask++) {
      long double total = 0.0L;
      for (int axis = 0; axis < 4; axis++) {
        if ((mask >> axis) & 1) {
          total += values[axis];
        } else {
          total -= values[axis];
        }
      }
      if (total > high[mask]) high[mask] = total;
      if (total < low[mask]) low[mask] = total;
    }
  }
  long double best = 0.0L;
  for (int mask = 0; mask < 16; mask++) {
    long double candidate = high[mask] - low[mask];
    if (candidate > best) best = candidate;
  }
  std::printf("%.3Lf\n", best);
  return 0;
}
