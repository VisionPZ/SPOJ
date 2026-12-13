#include <cstdio>
#include <vector>

namespace {

using i64 = long long;
using u64 = unsigned long long;

i64 gcd(i64 a, i64 b) {
  while (b != 0) {
    i64 t = a % b;
    a = b;
    b = t;
  }
  return a;
}

i64 inverse(i64 a, i64 m) {
  i64 oldR = a, r = m;
  i64 oldS = 1, s = 0;
  while (r != 0) {
    i64 q = oldR / r;
    i64 t = oldR - q * r;
    oldR = r;
    r = t;
    t = oldS - q * s;
    oldS = s;
    s = t;
  }
  oldS %= m;
  if (oldS < 0) oldS += m;
  return oldS;
}

struct Table {
  std::vector<i64> keys;
  std::vector<int> values;
  std::vector<unsigned> stamp;
  unsigned generation = 0;
  std::size_t mask = 0;

  void init(std::size_t want) {
    std::size_t size = 1;
    while (size < want * 2) size <<= 1;
    if (keys.size() != size) {
      keys.assign(size, -1);
      values.assign(size, -1);
      stamp.assign(size, 0);
      generation = 0;
    }
    mask = size - 1;
    ++generation;
  }

  static std::size_t hash(i64 key) {
    u64 h = static_cast<u64>(key);
    h ^= h >> 33;
    h *= 0xff51afd7ed558ccdULL;
    h ^= h >> 33;
    return static_cast<std::size_t>(h);
  }

  void put(i64 key, int value) {
    std::size_t pos = hash(key) & mask;
    while (stamp[pos] == generation) {
      if (keys[pos] == key) return;
      pos = (pos + 1) & mask;
    }
    stamp[pos] = generation;
    keys[pos] = key;
    values[pos] = value;
  }

  int get(i64 key) const {
    std::size_t pos = hash(key) & mask;
    while (stamp[pos] == generation) {
      if (keys[pos] == key) return values[pos];
      pos = (pos + 1) & mask;
    }
    return -1;
  }
};

struct Solver {
  Table table;
  i64 cachedBase = -1;
  i64 cachedMod = -1;
  i64 cachedStep = 0;

  i64 babyGiant(i64 base, i64 target, i64 mod) {
    i64 n = 1;
    while (n * n < mod) ++n;
    if (base != cachedBase || mod != cachedMod) {
      table.init(static_cast<std::size_t>(n));
      i64 power = 1 % mod;
      for (i64 j = 0; j < n; ++j) {
        table.put(power, static_cast<int>(j));
        power = power * base % mod;
      }
      cachedBase = base;
      cachedMod = mod;
      cachedStep = inverse(power, mod);
    }
    i64 gamma = target % mod;
    for (i64 i = 0; i < n; ++i) {
      int j = table.get(gamma);
      if (j >= 0) return i * n + j;
      gamma = gamma * cachedStep % mod;
    }
    return -1;
  }

  i64 smallestExponent(i64 x, i64 z, i64 k) {
    if (z == 1) return 0;
    x %= z;
    k %= z;
    i64 power = 1 % z;
    for (i64 y = 0; y <= 64; ++y) {
      if (power == k) return y;
      power = power * x % z;
    }
    i64 mod = z;
    i64 target = k;
    i64 removed = 0;
    while (true) {
      i64 g = gcd(x % mod, mod);
      if (g == 1) break;
      if (target % g != 0) return -1;
      target /= g;
      mod /= g;
      target = target * inverse((x / g) % mod, mod) % mod;
      ++removed;
    }
    if (mod == 1) return removed;
    i64 t = babyGiant(x % mod, target, mod);
    if (t < 0) return -1;
    return removed + t;
  }
};

}

int main() {
  Solver solver;
  while (true) {
    i64 x, z, k;
    if (std::scanf("%lld %lld %lld", &x, &z, &k) != 3) return 0;
    if (x == 0 && z == 0 && k == 0) return 0;
    i64 answer = solver.smallestExponent(x, z, k);
    if (answer < 0) {
      std::printf("No Solution\n");
    } else {
      std::printf("%lld\n", answer);
    }
  }
}
