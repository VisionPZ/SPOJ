#include <cstdio>
#include <string>
#include <vector>

namespace {

const int kMaxLimit = 1000000;
const int kBase = 1000000000;
const int kMaxLimbs = 12;

struct BigKey {
  int limbs[kMaxLimbs];
  int count;
};

std::vector<int> primes;

void buildPrimes() {
  static bool composite[kMaxLimit + 1];
  for (int value = 2; value <= kMaxLimit; ++value) {
    if (composite[value]) continue;
    primes.push_back(value);
    for (long long multiple = static_cast<long long>(value) * value;
         multiple <= kMaxLimit; multiple += value) {
      composite[static_cast<int>(multiple)] = true;
    }
  }
}

BigKey parseKey(const std::string& text) {
  std::size_t first = text.find_first_not_of('0');
  if (first == std::string::npos) first = text.size() - 1;
  BigKey key = {};
  int start = static_cast<int>(first);
  int length = static_cast<int>(text.size()) - start;
  key.count = (length + 8) / 9;
  int position = static_cast<int>(text.size());
  for (int index = 0; index < key.count; ++index) {
    int take = position - start;
    if (take > 9) take = 9;
    int value = 0;
    for (int offset = 0; offset < take; ++offset) {
      value = value * 10 + (text[position - take + offset] - '0');
    }
    key.limbs[index] = value;
    position -= take;
  }
  return key;
}

int remainder(const BigKey& key, int divisor) {
  long long rest = 0;
  for (int index = key.count - 1; index >= 0; --index) {
    rest = (rest * kBase + key.limbs[index]) % divisor;
  }
  return static_cast<int>(rest);
}

bool isZero(const char* text) {
  for (; *text != '\0'; ++text) {
    if (*text != '0') return false;
  }
  return true;
}

}

int main() {
  buildPrimes();
  char buffer[128];
  while (true) {
    int limit = 0;
    if (std::scanf("%127s %d", buffer, &limit) != 2) break;
    if (limit == 0 && isZero(buffer)) break;
    BigKey key = parseKey(buffer);
    int smallest = 0;
    for (std::size_t index = 0; index < primes.size(); ++index) {
      int prime = primes[index];
      if (prime >= limit) break;
      if (remainder(key, prime) == 0) {
        smallest = prime;
        break;
      }
    }
    if (smallest == 0) {
      std::printf("GOOD\n");
    } else {
      std::printf("BAD %d\n", smallest);
    }
  }
  return 0;
}
