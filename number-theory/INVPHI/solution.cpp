#include <algorithm>
#include <climits>
#include <cstdint>
#include <cstdio>
#include <unordered_map>
#include <vector>

using u32 = std::uint32_t;
using u64 = std::uint64_t;

static const u32 SIEVE_LIMIT = 202918037;

static std::vector<u32> trialPrimes;
static std::unordered_map<u64, u64> stateMemo;
static u64 nodeBudget;

static u64 powMod(u64 base, u64 exponent, u64 modulus) {
  u64 result = 1;
  base %= modulus;
  while (exponent > 0) {
    if ((exponent & 1) != 0) result = result * base % modulus;
    base = base * base % modulus;
    exponent >>= 1;
  }
  return result;
}

static bool isPrime(u32 value) {
  if (value < 2) return false;
  static const u32 tiny[] = {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37};
  for (u32 p : tiny) {
    if (value % p == 0) return value == p;
  }
  u32 odd = value - 1;
  int twos = 0;
  while ((odd & 1) == 0) {
    odd >>= 1;
    ++twos;
  }
  static const u32 bases[] = {2, 3, 5, 7};
  for (u32 a : bases) {
    u64 x = powMod(a, odd, value);
    if (x == 1 || x == value - 1) continue;
    bool composite = true;
    for (int r = 1; r < twos; ++r) {
      x = x * x % value;
      if (x == value - 1) {
        composite = false;
        break;
      }
    }
    if (composite) return false;
  }
  return true;
}

static std::vector<u32> divisorsOf(u32 value) {
  std::vector<u32> divisors(1, 1);
  u32 rest = value;
  for (u32 p : trialPrimes) {
    if (static_cast<u64>(p) * p > rest) break;
    if (rest % p != 0) continue;
    std::size_t base = divisors.size();
    u32 power = 1;
    while (rest % p == 0) {
      rest /= p;
      power *= p;
      for (std::size_t i = 0; i < base; ++i)
        divisors.push_back(divisors[i] * power);
    }
  }
  if (rest > 1) {
    std::size_t base = divisors.size();
    for (std::size_t i = 0; i < base; ++i)
      divisors.push_back(divisors[i] * rest);
  }
  std::sort(divisors.begin(), divisors.end());
  return divisors;
}

static u64 searchOdd(u32 remaining, u32 minPrime) {
  if (remaining == 1) return 1;
  if ((remaining & 1) != 0) return ULLONG_MAX;
  u64 key = (static_cast<u64>(remaining) << 32) | minPrime;
  auto found = stateMemo.find(key);
  if (found != stateMemo.end()) return found->second;
  if (nodeBudget == 0) return ULLONG_MAX;
  --nodeBudget;
  u64 best = ULLONG_MAX;
  std::vector<u32> divisors = divisorsOf(remaining);
  for (u32 d : divisors) {
    u32 p = d + 1;
    if (p < minPrime || p < 3) continue;
    if (!isPrime(p)) continue;
    u64 cost = p - 1;
    u64 power = p;
    while (cost <= remaining && remaining % static_cast<u32>(cost) == 0) {
      u64 sub = searchOdd(remaining / static_cast<u32>(cost), p + 1);
      if (sub != ULLONG_MAX && sub <= ULLONG_MAX / power) {
        u64 candidate = power * sub;
        if (candidate < best) best = candidate;
      }
      cost *= p;
      power *= p;
    }
  }
  stateMemo.emplace(key, best);
  return best;
}

static u64 minOddInverse(u32 value, std::unordered_map<u32, u64>& cache) {
  auto found = cache.find(value);
  if (found != cache.end()) return found->second;
  u64 answer = ULLONG_MAX;
  if (value == 1) {
    answer = 1;
  } else if ((value & 1) == 0) {
    if (stateMemo.size() > (1u << 21)) stateMemo.clear();
    answer = searchOdd(value, 3);
  }
  cache.emplace(value, answer);
  return answer;
}

static u64 solve(u32 value, std::unordered_map<u32, u64>& cache) {
  u64 answer = minOddInverse(value, cache);
  u32 target = value;
  u64 power = 2;
  while (true) {
    u64 odd = minOddInverse(target, cache);
    if (odd != ULLONG_MAX && odd * power < answer) answer = odd * power;
    if (target <= 1 || (target & 1) != 0) break;
    target >>= 1;
    power <<= 1;
  }
  return answer;
}

static std::vector<u32> smallPrimesUpTo(u32 limit) {
  std::vector<bool> composite(limit + 1, false);
  std::vector<u32> primes;
  for (u32 i = 2; i <= limit; ++i) {
    if (composite[i]) continue;
    primes.push_back(i);
    for (u64 j = static_cast<u64>(i) * i; j <= limit; j += i)
      composite[static_cast<std::size_t>(j)] = true;
  }
  return primes;
}

static void sieveAnswers(std::vector<std::uint8_t>& queried,
                         std::unordered_map<u32, u64>& answers, u32 wanted) {
  const u32 root = 14246;
  std::vector<u32> primes = smallPrimesUpTo(root);
  const u32 segment = 1u << 19;
  std::vector<u32> rem(segment), phi(segment);
  for (u32 lo = 1; lo < SIEVE_LIMIT && wanted > 0; lo += segment) {
    u32 hi = lo + segment - 1;
    if (hi >= SIEVE_LIMIT) hi = SIEVE_LIMIT - 1;
    u32 len = hi - lo + 1;
    for (u32 i = 0; i < len; ++i) {
      rem[i] = lo + i;
      phi[i] = lo + i;
    }
    for (u32 p : primes) {
      u64 start = (static_cast<u64>(lo) + p - 1) / p * p;
      for (u64 m = start; m <= hi; m += p) {
        u32 idx = static_cast<u32>(m - lo);
        if (rem[idx] % p != 0) continue;
        phi[idx] -= phi[idx] / p;
        do {
          rem[idx] /= p;
        } while (rem[idx] % p == 0);
      }
    }
    for (u32 i = 0; i < len; ++i) {
      if (rem[i] > 1) phi[i] -= phi[i] / rem[i];
      u32 n = phi[i];
      if (n == 0 || n > 100000000u) continue;
      if (((queried[n >> 3] >> (n & 7)) & 1) == 0) continue;
      if (answers.find(n) != answers.end()) continue;
      answers.emplace(n, lo + i);
      --wanted;
    }
  }
}

int main() {
  trialPrimes = smallPrimesUpTo(10000);

  int caseCount = 0;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  std::vector<u32> queries;
  queries.reserve(static_cast<std::size_t>(caseCount < 0 ? 0 : caseCount));
  std::vector<std::uint8_t> queried(100000000u / 8 + 2, 0);
  std::unordered_map<u32, u64> answers;
  u32 wanted = 0;
  for (int i = 0; i < caseCount; ++i) {
    u32 value = 0;
    if (std::scanf("%u", &value) != 1) return 0;
    queries.push_back(value);
    if (value == 1) {
      if (answers.find(1) == answers.end()) answers.emplace(1, 1);
    } else if ((value & 1) == 0 && value <= 100000000u) {
      if (((queried[value >> 3] >> (value & 7)) & 1) == 0 && answers.find(value) == answers.end()) {
        queried[value >> 3] |= static_cast<std::uint8_t>(1u << (value & 7));
        ++wanted;
      }
    }
  }

  if (wanted > 0) sieveAnswers(queried, answers, wanted);

  std::unordered_map<u32, u64> cache;
  cache.reserve(1 << 18);
  cache.max_load_factor(0.9f);
  stateMemo.reserve(1 << 14);
  stateMemo.max_load_factor(0.9f);
  nodeBudget = 100000000;
  for (const u32& value : queries) {
    if (answers.find(value) != answers.end()) continue;
    if (value != 1 && (value & 1) != 0) {
      answers.emplace(value, ULLONG_MAX);
      continue;
    }
    u64 result = solve(value, cache);
    answers.emplace(value, result);
  }

  for (const u32& value : queries) {
    u64 answer = answers[value];
    if (answer == ULLONG_MAX) {
      std::printf("-1\n");
    } else {
      std::printf("%llu\n", static_cast<unsigned long long>(answer));
    }
  }
  return 0;
}
