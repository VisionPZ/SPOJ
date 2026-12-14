#include <algorithm>
#include <cstdio>
#include <vector>

namespace {

char buffer[1 << 16];
int length = 0;
int offset = 0;

int nextChar() {
  if (offset == length) {
    length = static_cast<int>(std::fread(buffer, 1, sizeof(buffer), stdin));
    offset = 0;
    if (length == 0) return -1;
  }
  return buffer[offset++];
}

bool readInt(long long &value) {
  int current = nextChar();
  while (current != -1 && (current < '0' || current > '9') && current != '-') {
    current = nextChar();
  }
  if (current == -1) return false;
  bool negative = current == '-';
  if (negative) current = nextChar();
  long long parsed = 0;
  while (current >= '0' && current <= '9') {
    parsed = parsed * 10 + (current - '0');
    current = nextChar();
  }
  value = negative ? -parsed : parsed;
  return true;
}

}

int main() {
  long long caseCount;
  if (!readInt(caseCount)) return 0;
  while (caseCount--) {
    long long n;
    if (!readInt(n)) return 0;
    std::vector<long long> height(n);
    for (long long i = 0; i < n; i++) {
      if (!readInt(height[i])) return 0;
    }
    long long best = 0;
    long long left = 0;
    long long right = n - 1;
    while (left < right) {
      long long current = (right - left) * std::min(height[left], height[right]);
      best = std::max(best, current);
      if (height[left] <= height[right]) {
        left++;
      } else {
        right--;
      }
    }
    std::printf("%lld\n", best);
  }
  return 0;
}
