#include <cstdio>
#include <algorithm>

typedef long long int64;

static const int MAXL = 2002;

int main() {
  int len1, len2;
  scanf("%d%d", &len1, &len2);

  static int arr1[MAXL], arr2[MAXL];
  static int prefix1[MAXL], prefix2[MAXL];
  prefix1[0] = 0;
  for (int i = 1; i <= len1; ++i) {
    scanf("%d", &arr1[i]);
    prefix1[i] = prefix1[i-1] + arr1[i];
  }
  prefix2[0] = 0;
  for (int j = 1; j <= len2; ++j) {
    scanf("%d", &arr2[j]);
    prefix2[j] = prefix2[j-1] + arr2[j];
  }

  static int64 table[MAXL][MAXL];
  static int64 colBest[MAXL];

  for (int j = 1; j <= len2; ++j) {
    table[1][j] = (int64)(arr1[1] - 1) * (int64)(prefix2[j] - j);
  }
  for (int i = 1; i <= len1; ++i) {
    table[i][1] = (int64)(arr2[1] - 1) * (int64)(prefix1[i] - i);
  }

  for (int i = 2; i <= len1; ++i) {
    int64 b1i = (int64)(arr1[i] - 1);
    int64 rowBest = table[i-1][1] - b1i * (int64)(prefix2[1] - 1);

    for (int j = 2; j <= len2; ++j) {
      int64 b2j = (int64)(arr2[j] - 1);

      int64 term1 = b1i * (int64)(prefix2[j] - j) + rowBest;

      if (i == 2) {
        colBest[j-1] = table[1][j-1] - b2j * (int64)(prefix1[1] - 1);
      } else {
        colBest[j-1] = std::min(colBest[j-1],
          table[i-1][j-1] - b2j * (int64)(prefix1[i-1] - (i-1)));
      }
      int64 term2 = b2j * (int64)(prefix1[i] - i) + colBest[j-1];

      table[i][j] = std::min(term1, term2);

      if (j < len2) {
        rowBest = std::min(rowBest,
          table[i-1][j] - b1i * (int64)(prefix2[j] - j));
      }
    }
  }

  printf("%lld\n", table[len1][len2]);
  return 0;
}