#include <cstdio>

namespace {

const int kMaxDigits = 256;

struct Affine {
  long long scale;
  long long shift;
};

Affine compose(const Affine &outer, const Affine &inner, long long mod) {
  Affine result;
  result.scale = outer.scale * inner.scale % mod;
  result.shift = (outer.scale * inner.shift + outer.shift) % mod;
  return result;
}

Affine square(const Affine &value, long long mod) {
  Affine result;
  result.scale = value.scale * value.scale % mod;
  result.shift = (value.scale * value.shift + value.shift) % mod;
  return result;
}

Affine tenthPower(const Affine &value, long long mod) {
  Affine squared = square(value, mod);
  Affine fourth = square(squared, mod);
  Affine fifth = compose(fourth, value, mod);
  return square(fifth, mod);
}

long long decimalMod(const char *digits, long long mod) {
  long long value = 0;
  for (const char *cursor = digits; *cursor != '\0'; cursor++) {
    value = (value * 10 + (*cursor - '0')) % mod;
  }
  return value;
}

}

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  char aDigits[kMaxDigits];
  char bDigits[kMaxDigits];
  char nDigits[kMaxDigits];
  for (int caseIndex = 0; caseIndex < caseCount; caseIndex++) {
    long long mod;
    if (std::scanf("%255s %255s %255s %lld", aDigits, bDigits, nDigits, &mod) != 4) {
      return 0;
    }
    Affine step;
    step.scale = decimalMod(aDigits, mod);
    step.shift = decimalMod(bDigits, mod);
    Affine powers[10];
    powers[0].scale = 1 % mod;
    powers[0].shift = 0;
    for (int digit = 1; digit < 10; digit++) {
      powers[digit] = compose(powers[digit - 1], step, mod);
    }
    Affine result;
    result.scale = 1 % mod;
    result.shift = 0;
    for (const char *cursor = nDigits; *cursor != '\0'; cursor++) {
      Affine tenth = tenthPower(result, mod);
      result = compose(tenth, powers[*cursor - '0'], mod);
    }
    std::printf("%lld\n", (result.scale + result.shift) % mod);
  }
  return 0;
}
