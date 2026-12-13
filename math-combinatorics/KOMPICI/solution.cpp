#include <cstdio>
#include <vector>

int main() {
  std::vector<char> data;
  char chunk[1 << 16];
  std::size_t got;
  while ((got = std::fread(chunk, 1, sizeof chunk, stdin)) > 0) {
    data.insert(data.end(), chunk, chunk + got);
  }
  const std::size_t size = data.size();
  std::size_t position = 0;
  while (position < size && (data[position] < '0' || data[position] > '9')) position++;
  if (position == size) return 0;
  long long count = 0;
  while (position < size && data[position] >= '0' && data[position] <= '9') {
    count = count * 10 + (data[position] - '0');
    position++;
  }
  static long long frequency[1024];
  for (long long index = 0; index < count; index++) {
    while (position < size && (data[position] < '0' || data[position] > '9')) position++;
    unsigned long long value = 0;
    while (position < size && data[position] >= '0' && data[position] <= '9') {
      value = value * 10 + static_cast<unsigned long long>(data[position] - '0');
      position++;
    }
    int mask = 0;
    do {
      mask |= 1 << static_cast<int>(value % 10);
      value /= 10;
    } while (value > 0);
    frequency[mask]++;
  }
  static long long subset[1024];
  for (int mask = 0; mask < 1024; mask++) subset[mask] = frequency[mask];
  for (int bit = 0; bit < 10; bit++) {
    for (int mask = 0; mask < 1024; mask++) {
      if (mask & (1 << bit)) subset[mask] += subset[mask ^ (1 << bit)];
    }
  }
  long long disjoint = 0;
  for (int mask = 0; mask < 1024; mask++) disjoint += frequency[mask] * subset[1023 ^ mask];
  disjoint /= 2;
  std::printf("%lld\n", count * (count - 1) / 2 - disjoint);
  return 0;
}
