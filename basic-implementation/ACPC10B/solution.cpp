#include <cstdio>

constexpr int kMaxValue = 1000;

static int digitSquareSum(int value) {
  int sum = 0;
  while (value > 0) {
    const int digit = value % 10;
    sum += digit * digit;
    value /= 10;
  }
  return sum;
}

static int buildPositions(int start, int positions[], int stamps[], int stamp,
                          int order[]) {
  int value = start;
  int index = 0;
  int length = 0;
  if (value >= kMaxValue) {
    value = digitSquareSum(value);
    index = 1;
  }
  while (stamps[value] != stamp) {
    stamps[value] = stamp;
    positions[value] = index;
    order[length] = value;
    length++;
    index++;
    value = digitSquareSum(value);
  }
  return length;
}

int main() {
  int positionsA[kMaxValue];
  int positionsB[kMaxValue];
  int stampsA[kMaxValue] = {0};
  int stampsB[kMaxValue] = {0};
  int orderA[kMaxValue];
  int orderB[kMaxValue];
  int stampA = 0;
  int stampB = 0;
  int a = 0;
  int b = 0;
  while (std::scanf("%d %d", &a, &b) == 2) {
    if (a == 0 && b == 0) {
      break;
    }
    stampA++;
    stampB++;
    const int lengthA = buildPositions(a, positionsA, stampsA, stampA, orderA);
    buildPositions(b, positionsB, stampsB, stampB, orderB);
    int best = a == b ? 2 : 0;
    for (int offset = 0; offset < lengthA; offset++) {
      const int value = orderA[offset];
      if (stampsB[value] == stampB) {
        const int total = positionsA[value] + positionsB[value] + 2;
        if (best == 0 || total < best) {
          best = total;
        }
      }
    }
    std::printf("%d %d %d\n", a, b, best);
  }
  return 0;
}
