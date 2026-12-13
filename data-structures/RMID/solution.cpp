#include <cstdio>
#include <functional>
#include <queue>
#include <vector>

int main() {
  static char input[1 << 20];
  static char output[1 << 20];
  std::setvbuf(stdin, input, _IOFBF, sizeof input);
  std::setvbuf(stdout, output, _IOFBF, sizeof output);
  std::priority_queue<int> lower;
  std::priority_queue<int, std::vector<int>, std::greater<int>> upper;
  while (true) {
    int value = 0;
    int scanned = std::scanf("%d", &value);
    if (scanned == EOF) break;
    if (scanned != 1) return 0;
    if (value == 0) {
      std::printf("\n");
      lower = std::priority_queue<int>();
      upper = std::priority_queue<int, std::vector<int>, std::greater<int>>();
    } else if (value == -1) {
      std::printf("%d\n", lower.top());
      lower.pop();
      if (upper.size() > lower.size()) {
        lower.push(upper.top());
        upper.pop();
      }
    } else {
      if (lower.empty() || value <= lower.top()) {
        lower.push(value);
      } else {
        upper.push(value);
      }
      if (lower.size() > upper.size() + 1) {
        upper.push(lower.top());
        lower.pop();
      } else if (upper.size() > lower.size()) {
        lower.push(upper.top());
        upper.pop();
      }
    }
  }
  return 0;
}
