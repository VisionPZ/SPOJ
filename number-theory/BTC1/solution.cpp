#include <cstdint>
#include <cstdio>

typedef unsigned long long Whole;
typedef __int128 Wide;

static const Whole prime = 2147482663ULL;
static const Whole generatorY = 1134517394ULL;

struct Point {
  Whole x;
  Whole y;
  bool atInfinity;
};

static Whole multiplyMod(Whole first, Whole second) {
  return static_cast<Whole>(static_cast<Wide>(first) * second % prime);
}

static Whole addMod(Whole first, Whole second) {
  first += second;
  if (first >= prime) first -= prime;
  return first;
}

static Whole subtractMod(Whole first, Whole second) {
  return first >= second ? first - second : first + prime - second;
}

static Whole powerMod(Whole base, Whole exponent) {
  Whole result = 1;
  while (exponent) {
    if (exponent & 1) result = multiplyMod(result, base);
    base = multiplyMod(base, base);
    exponent >>= 1;
  }
  return result;
}

static Whole inverseMod(Whole value) {
  return powerMod(value, prime - 2);
}

static Point addPoints(const Point &first, const Point &second) {
  if (first.atInfinity) return second;
  if (second.atInfinity) return first;
  Whole numerator;
  Whole denominator;
  if (first.x == second.x) {
    if (addMod(first.y, second.y) == 0) return {0, 0, true};
    numerator = multiplyMod(3, multiplyMod(first.x, first.x));
    denominator = multiplyMod(2, first.y);
  } else {
    numerator = subtractMod(second.y, first.y);
    denominator = subtractMod(second.x, first.x);
  }
  const Whole lambda = multiplyMod(numerator, inverseMod(denominator));
  const Whole x = subtractMod(subtractMod(multiplyMod(lambda, lambda), first.x), second.x);
  const Whole y = subtractMod(multiplyMod(lambda, subtractMod(first.x, x)), first.y);
  return {x, y, false};
}

static Point multiplyPoint(Point base, Whole scalar) {
  Point result{0, 0, true};
  while (scalar) {
    if (scalar & 1) result = addPoints(result, base);
    base = addPoints(base, base);
    scalar >>= 1;
  }
  return result;
}

int main() {
  int keyCount;
  if (std::scanf("%d", &keyCount) != 1) return 0;
  const Point generator{1, generatorY, false};
  for (int index = 0; index < keyCount; index++) {
    Whole key;
    if (std::scanf("%llx", &key) != 1) break;
    const Point publicKey = multiplyPoint(generator, key);
    std::printf("%02llx%08llx\n", (publicKey.y & 1) ? 3ULL : 2ULL, publicKey.x);
  }
  return 0;
}
