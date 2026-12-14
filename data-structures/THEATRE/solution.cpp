#include <cstdio>
#include <vector>

int main() {
  int count;
  if (std::scanf("%d", &count) != 1) return 0;
  std::vector<int> heights(static_cast<std::size_t>(count));
  for (auto& height : heights) {
    if (std::scanf("%d", &height) != 1) return 0;
  }
  std::vector<int> stack;
  stack.reserve(heights.size());
  long long product = 1;
  const long long modulus = 1000000007;
  for (std::size_t index = heights.size(); index-- > 0;) {
    const int height = heights[index];
    while (!stack.empty() && stack.back() <= height) stack.pop_back();
    const long long blocker = stack.empty() ? 1 : stack.back();
    product = product * blocker % modulus;
    stack.push_back(height);
  }
  std::printf("%lld\n", product);
  return 0;
}
