#include <bitset>
#include <cstdio>
#include <vector>

int main() {
  int numberLimit = 0;
  int wantedSum = 0;
  if (std::scanf("%d %d", &numberLimit, &wantedSum) != 2) return 0;
  const long long totalSum = 1LL * numberLimit * (numberLimit + 1) / 2;
  const long long plusTarget = (wantedSum + totalSum - 2) / 2;
  if ((wantedSum + totalSum) % 2 != 0 || plusTarget < 0 ||
      plusTarget > totalSum - 1) {
    std::printf("Impossible\n");
    return 0;
  }
  const int maxSum = 125250;
  std::vector<std::bitset<maxSum + 1>> reachable(numberLimit + 1);
  reachable[1].set(0);
  for (int value = 2; value <= numberLimit; ++value) {
    reachable[value] = reachable[value - 1] | (reachable[value - 1] << value);
  }
  if (!reachable[numberLimit].test(static_cast<std::size_t>(plusTarget))) {
    std::printf("Impossible\n");
    return 0;
  }
  std::vector<char> hasPlusSign(numberLimit + 1, 0);
  long long remaining = plusTarget;
  for (int value = numberLimit; value >= 2; --value) {
    if (remaining >= 0 &&
        reachable[value - 1].test(static_cast<std::size_t>(remaining))) {
      hasPlusSign[value] = 0;
    } else {
      hasPlusSign[value] = 1;
      remaining -= value;
    }
  }
  std::printf("1");
  for (int value = 2; value <= numberLimit; ++value) {
    std::printf("%c%d", hasPlusSign[value] ? '+' : '-', value);
  }
  std::printf("\n");
  return 0;
}
