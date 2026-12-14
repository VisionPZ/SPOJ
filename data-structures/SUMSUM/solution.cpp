#include <cstdio>

namespace {

constexpr int MAXN = 100005;
constexpr int BITS = 27;

int fenwick[MAXN][BITS];
int values[MAXN];

}

int main() {
  int elementCount;
  int queryCount;
  while (std::scanf("%d %d", &elementCount, &queryCount) == 2) {
    for (int index = 1; index <= elementCount; index++) {
      if (std::scanf("%d", &values[index]) != 1) return 0;
    }
    for (int index = 1; index <= elementCount; index++) {
      for (int bit = 0; bit < BITS; bit++) {
        fenwick[index][bit] = (values[index] >> bit) & 1;
      }
    }
    for (int index = 1; index <= elementCount; index++) {
      int parent = index + (index & -index);
      if (parent <= elementCount) {
        for (int bit = 0; bit < BITS; bit++) {
          fenwick[parent][bit] += fenwick[index][bit];
        }
      }
    }
    for (int query = 0; query < queryCount; query++) {
      int type;
      if (std::scanf("%d", &type) != 1) return 0;
      if (type == 1) {
        int newValue;
        int index;
        if (std::scanf("%d %d", &newValue, &index) != 2) return 0;
        int delta[BITS];
        for (int bit = 0; bit < BITS; bit++) {
          delta[bit] = ((newValue >> bit) & 1) - ((values[index] >> bit) & 1);
        }
        values[index] = newValue;
        for (int node = index; node <= elementCount; node += node & -node) {
          for (int bit = 0; bit < BITS; bit++) {
            fenwick[node][bit] += delta[bit];
          }
        }
      } else {
        char operation[4];
        int left;
        int right;
        if (std::scanf("%3s %d %d", operation, &left, &right) != 3) return 0;
        int high[BITS] = {};
        int low[BITS] = {};
        for (int node = right; node > 0; node -= node & -node) {
          for (int bit = 0; bit < BITS; bit++) {
            high[bit] += fenwick[node][bit];
          }
        }
        for (int node = left - 1; node > 0; node -= node & -node) {
          for (int bit = 0; bit < BITS; bit++) {
            low[bit] += fenwick[node][bit];
          }
        }
        long long length = right - left + 1;
        long long totalPairs = length * (length - 1) / 2;
        long long answer = 0;
        for (int bit = 0; bit < BITS; bit++) {
          long long ones = high[bit] - low[bit];
          long long zeroes = length - ones;
          long long pairs;
          if (operation[0] == 'X') {
            pairs = ones * zeroes;
          } else if (operation[0] == 'A') {
            pairs = ones * (ones - 1) / 2;
          } else {
            pairs = totalPairs - zeroes * (zeroes - 1) / 2;
          }
          answer += pairs << bit;
        }
        std::printf("%lld\n", answer);
      }
    }
  }
  return 0;
}
