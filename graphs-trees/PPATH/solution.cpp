#include <cstdio>
#include <cstring>
#include <queue>

static bool isPrime[10000];
static int distance[10000];

static int shortest(int start, int goal) {
  if (start == goal) return 0;
  std::memset(distance, -1, sizeof(distance));
  std::queue<int> pending;
  distance[start] = 0;
  pending.push(start);
  static const int powers[4] = {1000, 100, 10, 1};
  while (!pending.empty()) {
    const int current = pending.front();
    pending.pop();
    for (int position = 0; position < 4; position++) {
      const int digit = (current / powers[position]) % 10;
      const int base = current - digit * powers[position];
      for (int replacement = 0; replacement <= 9; replacement++) {
        if (position == 0 && replacement == 0) continue;
        if (replacement == digit) continue;
        const int next = base + replacement * powers[position];
        if (!isPrime[next] || distance[next] >= 0) continue;
        distance[next] = distance[current] + 1;
        if (next == goal) return distance[next];
        pending.push(next);
      }
    }
  }
  return -1;
}

int main() {
  static bool composite[10000];
  for (int value = 2; value * value < 10000; value++) {
    if (composite[value]) continue;
    for (int multiple = value * value; multiple < 10000; multiple += value) {
      composite[multiple] = true;
    }
  }
  for (int value = 1000; value < 10000; value++) isPrime[value] = !composite[value];
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int start, goal;
    if (std::scanf("%d %d", &start, &goal) != 2) return 0;
    const int steps = shortest(start, goal);
    if (steps < 0) {
      std::printf("Impossible\n");
    } else {
      std::printf("%d\n", steps);
    }
  }
  return 0;
}
