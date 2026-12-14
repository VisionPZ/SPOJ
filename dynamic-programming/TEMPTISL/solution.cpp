#include <cstdio>

int main() {
  int vertexCount = 0;
  int steps = 0;
  while (std::scanf("%d %d", &vertexCount, &steps) == 2) {
    if (vertexCount == -1 || steps == -1) break;
    int start = 0;
    int target = 0;
    if (std::scanf("%d %d", &start, &target) != 2) break;
    if (start == -1 || target == -1) break;
    if (vertexCount <= 0) {
      std::printf("0\n");
      continue;
    }
    start--;
    target--;
    long long current[55] = {0};
    long long next[55] = {0};
    current[start] = 1;
    for (int step = 0; step < steps; step++) {
      for (int vertex = 0; vertex < vertexCount; vertex++) next[vertex] = 0;
      for (int vertex = 0; vertex < vertexCount; vertex++) {
        if (current[vertex] == 0) continue;
        next[(vertex + 1) % vertexCount] += current[vertex];
        next[(vertex + vertexCount - 1) % vertexCount] += current[vertex];
      }
      for (int vertex = 0; vertex < vertexCount; vertex++) {
        current[vertex] = next[vertex];
      }
    }
    std::printf("%lld\n", current[target]);
  }
  return 0;
}
