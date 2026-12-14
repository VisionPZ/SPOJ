#include <algorithm>
#include <cstdio>

namespace {

const int MAX_INGREDIENTS = 100;

int servingNeed[MAX_INGREDIENTS];
int available[MAX_INGREDIENTS];
int smallSize[MAX_INGREDIENTS];
int smallPrice[MAX_INGREDIENTS];
int largeSize[MAX_INGREDIENTS];
int largePrice[MAX_INGREDIENTS];
int ingredientCount;
long long budget;

int greatestCommonDivisor(int first, int second) {
  while (second != 0) {
    int remainder = first % second;
    first = second;
    second = remainder;
  }
  return first;
}

long long ingredientCost(long long need, int firstSize, int firstPrice,
                         int secondSize, int secondPrice) {
  if (need <= 0) return 0;
  if ((long long)firstPrice * secondSize > (long long)secondPrice * firstSize) {
    std::swap(firstSize, secondSize);
    std::swap(firstPrice, secondPrice);
  }
  int limit = firstSize / greatestCommonDivisor(firstSize, secondSize);
  long long best = -1;
  for (int other = 0; other < limit; other++) {
    long long rest = need - (long long)other * secondSize;
    long long count = rest <= 0 ? 0 : (rest + firstSize - 1) / firstSize;
    long long cost = (long long)other * secondPrice + count * firstPrice;
    if (best < 0 || cost < best) best = cost;
  }
  return best;
}

long long totalCost(long long servings) {
  long long sum = 0;
  for (int i = 0; i < ingredientCount; i++) {
    long long need = servings * servingNeed[i] - available[i];
    sum += ingredientCost(need, smallSize[i], smallPrice[i], largeSize[i],
                          largePrice[i]);
    if (sum > budget) return sum;
  }
  return sum;
}

bool readCase() {
  if (std::scanf("%d %lld", &ingredientCount, &budget) != 2) return false;
  for (int i = 0; i < ingredientCount; i++) {
    if (std::scanf("%d %d %d %d %d %d", &servingNeed[i], &available[i],
                   &smallSize[i], &smallPrice[i], &largeSize[i],
                   &largePrice[i]) != 6) {
      return false;
    }
  }
  return true;
}

}

int main() {
  while (readCase()) {
    long long low = 0;
    long long high = 1;
    while (totalCost(high) <= budget) {
      low = high;
      high *= 2;
    }
    while (low + 1 < high) {
      long long middle = low + (high - low) / 2;
      if (totalCost(middle) <= budget) {
        low = middle;
      } else {
        high = middle;
      }
    }
    std::printf("%lld\n", low);
  }
  return 0;
}
