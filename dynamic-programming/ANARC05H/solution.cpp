#include <cstdio>
#include <cstring>

static char digits[32];
static int length;
static long long memo[32][256];
static bool computed[32][256];

static long long countGroupings(int position, int previousSum) {
  if (position == length) return 1;
  if (computed[position][previousSum]) return memo[position][previousSum];
  long long total = 0;
  int groupSum = 0;
  for (int end = position; end < length; end++) {
    groupSum += digits[end] - '0';
    if (groupSum >= previousSum) total += countGroupings(end + 1, groupSum);
  }
  computed[position][previousSum] = true;
  memo[position][previousSum] = total;
  return total;
}

int main() {
  char line[64];
  int caseNumber = 0;
  while (std::scanf("%63s", line) == 1) {
    if (std::strcmp(line, "bye") == 0) break;
    length = static_cast<int>(std::strlen(line));
    std::memcpy(digits, line, length + 1);
    std::memset(computed, 0, sizeof(computed));
    std::printf("%d. %lld\n", ++caseNumber, countGroupings(0, 0));
  }
  return 0;
}
