#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  for (int caseIndex = 1; caseIndex <= caseCount; caseIndex++) {
    int nodeCount;
    if (std::scanf("%d", &nodeCount) != 1) return 0;
    int children[101] = {0};
    int seen[101] = {0};
    int stack[101];
    int top = 0;
    for (int token = 0; token < 2 * nodeCount; token++) {
      int node;
      if (std::scanf("%d", &node) != 1) return 0;
      if (seen[node] == 0) {
        seen[node] = 1;
        if (top > 0) children[stack[top - 1]]++;
        stack[top++] = node;
      } else {
        top--;
      }
    }
    std::printf("Case %d:\n", caseIndex);
    for (int node = 1; node <= nodeCount; node++) {
      std::printf("%d -> %d\n", node, children[node]);
    }
    std::printf("\n");
  }
  return 0;
}
