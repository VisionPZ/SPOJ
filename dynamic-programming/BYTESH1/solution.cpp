#include <cstdio>
#include <vector>

int main() {
  const int limit = 1000000;
  const int modulus = 10000;
  std::vector<int> ways(limit + 1);
  ways[0] = 1;
  ways[1] = 1;
  ways[2] = 2;
  for (int length = 3; length <= limit; length++) {
    ways[length] = (2 * ways[length - 1] + ways[length - 3]) % modulus;
  }
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  for (int index = 0; index < caseCount; index++) {
    int length;
    if (std::scanf("%d", &length) != 1) return 0;
    std::printf("%d\n", ways[length]);
  }
  return 0;
}
