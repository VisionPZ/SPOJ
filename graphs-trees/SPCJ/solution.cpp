#include <algorithm>
#include <cstdio>
#include <functional>
#include <utility>
#include <vector>

namespace {
char chunk[1 << 16];
int chunkLength = 0;
int chunkPosition = 0;

int nextChar() {
  if (chunkPosition == chunkLength) {
    chunkLength = static_cast<int>(std::fread(chunk, 1, sizeof(chunk), stdin));
    chunkPosition = 0;
    if (chunkLength <= 0) return -1;
  }
  return static_cast<unsigned char>(chunk[chunkPosition++]);
}

bool readLongLong(long long &value) {
  int current = nextChar();
  while (current != -1 && (current < '0' || current > '9')) current = nextChar();
  if (current == -1) return false;
  value = 0;
  while (current >= '0' && current <= '9') {
    value = value * 10 + (current - '0');
    current = nextChar();
  }
  return true;
}
}

int main() {
  long long caseCount = 0;
  if (!readLongLong(caseCount)) return 0;
  std::vector<long long> values;
  std::vector<std::pair<long long, long long>> groups;
  std::vector<long long> leftover;
  for (long long test = 0; test < caseCount; test++) {
    long long elementCount = 0;
    if (!readLongLong(elementCount)) return 0;
    values.clear();
    values.reserve(static_cast<size_t>(elementCount));
    for (long long index = 0; index < elementCount; index++) {
      long long value = 0;
      if (!readLongLong(value)) return 0;
      values.push_back(value);
    }
    std::sort(values.begin(), values.end(), std::greater<long long>());
    groups.clear();
    for (size_t index = 0; index < values.size();) {
      size_t end = index;
      while (end < values.size() && values[end] == values[index]) end++;
      groups.emplace_back(values[index], static_cast<long long>(end - index));
      index = end;
    }
    leftover.assign(groups.size(), 0);
    long long pairs = 0;
    for (size_t index = 0; index < groups.size(); index++) {
      long long value = groups[index].first;
      long long count = groups[index].second;
      long long available = 0;
      for (long long child : {value * 2, value * 2 + 1}) {
        size_t low = 0;
        size_t high = index;
        while (low < high) {
          size_t middle = low + (high - low) / 2;
          if (groups[middle].first > child) {
            low = middle + 1;
          } else {
            high = middle;
          }
        }
        if (low < index && groups[low].first == child) {
          available += leftover[low];
        }
      }
      long long matched = count < available ? count : available;
      pairs += matched;
      leftover[index] = count - matched;
    }
    std::printf("%lld\n", pairs);
  }
  return 0;
}
