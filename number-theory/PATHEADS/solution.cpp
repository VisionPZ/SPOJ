#include <cstdio>
#include <vector>

int main() {
  int cowCount;
  if (std::scanf("%d", &cowCount) != 1) return 0;
  std::vector<int> values(cowCount);
  static int frequency[1000001];
  static int pats[1000001];
  int largest = 0;
  for (int index = 0; index < cowCount; index++) {
    if (std::scanf("%d", &values[index]) != 1) return 0;
    frequency[values[index]]++;
    if (values[index] > largest) largest = values[index];
  }
  for (int divisor = 1; divisor <= largest; divisor++) {
    int many = frequency[divisor];
    if (many == 0) continue;
    for (int multiple = divisor; multiple <= largest; multiple += divisor) {
      pats[multiple] += many;
    }
  }
  for (int index = 0; index < cowCount; index++) {
    std::printf("%d\n", pats[values[index]] - 1);
  }
  return 0;
}
