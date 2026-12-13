#include <cstdio>

constexpr int LIMIT = 100000;

int tree[LIMIT + 1];
int bloomed[LIMIT + 1];

void add(int index, int delta) {
  for (; index <= LIMIT; index += index & -index) tree[index] += delta;
}

int count(int index) {
  int total = 0;
  for (; index > 0; index -= index & -index) total += tree[index];
  return total;
}

int main() {
  int days;
  if (std::scanf("%d", &days) != 1) return 0;
  for (int day = 0; day < days; day++) {
    int left, right;
    if (std::scanf("%d %d", &left, &right) != 2) return 0;
    int atLeft = count(left);
    int atRight = count(right);
    std::printf("%d\n", atLeft - bloomed[left] + atRight - bloomed[right]);
    bloomed[left] = atLeft;
    bloomed[right] = atRight;
    add(left + 1, 1);
    add(right, -1);
  }
  return 0;
}
