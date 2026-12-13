#include <climits>
#include <cstdio>

int main() {
  int n;
  if (std::scanf("%d", &n) != 1) return 0;
  static int stack[1000000];
  int top = 0;
  long long answer = 0;
  for (int i = 0; i < n; i++) {
    int value;
    if (std::scanf("%d", &value) != 1) return 0;
    while (top > 0 && stack[top - 1] < value) {
      top--;
      int left = top > 0 ? stack[top - 1] : INT_MAX;
      answer += left < value ? left : value;
    }
    stack[top++] = value;
  }
  while (top > 1) {
    top--;
    answer += stack[top - 1];
  }
  std::printf("%lld\n", answer);
  return 0;
}
