#include <cstdio>
#include <queue>
#include <vector>
#include <functional>

static int priceCount[1000001];

int readInt() {
  int result = 0;
  int c = getchar_unlocked();
  while (c < '0') c = getchar_unlocked();
  while (c >= '0') {
    result = result * 10 + (c - '0');
    c = getchar_unlocked();
  }
  return result;
}

int main() {
  int dayCount = readInt();
  long long totalPrize = 0;
  std::priority_queue<int, std::vector<int>, std::greater<int> > lowestPrices;
  std::priority_queue<int> highestPrices;
  for (int day = 0; day < dayCount; ++day) {
    int receiptCount = readInt();
    for (int i = 0; i < receiptCount; ++i) {
      int price = readInt();
      ++priceCount[price];
      lowestPrices.push(price);
      highestPrices.push(price);
    }
    while (priceCount[lowestPrices.top()] == 0) lowestPrices.pop();
    while (priceCount[highestPrices.top()] == 0) highestPrices.pop();
    int lowPrice = lowestPrices.top();
    int highPrice = highestPrices.top();
    totalPrize += highPrice - lowPrice;
    --priceCount[lowPrice];
    --priceCount[highPrice];
  }
  std::printf("%lld\n", totalPrize);
  return 0;
}
