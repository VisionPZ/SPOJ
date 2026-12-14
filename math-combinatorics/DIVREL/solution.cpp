#include <algorithm>
#include <cstdio>
#include <vector>

int n;
int value[205];
std::vector<int> edges[205];
int matchRight[205];
bool seen[205];

bool augment(int left) {
  for (int right : edges[left]) {
    if (seen[right]) continue;
    seen[right] = true;
    if (matchRight[right] == -1 || augment(matchRight[right])) {
      matchRight[right] = left;
      return true;
    }
  }
  return false;
}

int main() {
  if (std::scanf("%d", &n) != 1) return 0;
  for (int i = 0; i < n; i++) {
    if (std::scanf("%d", &value[i]) != 1) return 0;
  }
  std::sort(value, value + n);
  for (int i = 0; i < n; i++) {
    for (int j = i + 1; j < n; j++) {
      if (value[j] % value[i] == 0) edges[i].push_back(j);
    }
  }
  std::fill(matchRight, matchRight + n, -1);
  for (int left = 0; left < n; left++) {
    std::fill(seen, seen + n, false);
    augment(left);
  }
  int matchLeft[205];
  std::fill(matchLeft, matchLeft + n, -1);
  for (int right = 0; right < n; right++) {
    if (matchRight[right] != -1) matchLeft[matchRight[right]] = right;
  }
  bool reachLeft[205] = {};
  bool reachRight[205] = {};
  std::vector<int> pending;
  for (int left = 0; left < n; left++) {
    if (matchLeft[left] == -1) {
      reachLeft[left] = true;
      pending.push_back(left);
    }
  }
  while (!pending.empty()) {
    int left = pending.back();
    pending.pop_back();
    for (int right : edges[left]) {
      if (matchLeft[left] == right || reachRight[right]) continue;
      reachRight[right] = true;
      if (matchRight[right] != -1 && !reachLeft[matchRight[right]]) {
        reachLeft[matchRight[right]] = true;
        pending.push_back(matchRight[right]);
      }
    }
  }
  std::vector<int> answer;
  for (int i = 0; i < n; i++) {
    if (reachLeft[i] && !reachRight[i]) answer.push_back(value[i]);
  }
  std::printf("%d\n", static_cast<int>(answer.size()));
  for (std::size_t i = 0; i < answer.size(); i++) {
    if (i > 0) std::printf(" ");
    std::printf("%d", answer[i]);
  }
  std::printf("\n");
  return 0;
}
