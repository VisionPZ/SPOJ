#include <cstdio>

int main() {
  int vertexCount;
  int caseIndex = 0;
  while (std::scanf("%d", &vertexCount) == 1 && vertexCount != 0) {
    caseIndex++;
    long long labelings = 1;
    for (int factor = 0; factor < vertexCount - 2; factor++) labelings *= vertexCount;
    std::printf("Case %d, N = %d, # of different labelings = %lld\n", caseIndex, vertexCount, labelings);
  }
  return 0;
}
