#include <cstdio>
#include <cstring>
#include <string>
#include <vector>

static const int maxLength = 105;
static int table[maxLength][maxLength];
static char first[maxLength];
static char second[maxLength];

int main() {
  while (std::scanf("%104s %104s", first, second) == 2) {
    const int firstLength = static_cast<int>(std::strlen(first));
    const int secondLength = static_cast<int>(std::strlen(second));
    for (int index = 0; index <= firstLength; index++) table[index][0] = 0;
    for (int index = 0; index <= secondLength; index++) table[0][index] = 0;
    for (int i = 1; i <= firstLength; i++) {
      for (int j = 1; j <= secondLength; j++) {
        if (first[i - 1] == second[j - 1]) {
          table[i][j] = table[i - 1][j - 1] + 1;
        } else {
          table[i][j] = table[i - 1][j] > table[i][j - 1]
              ? table[i - 1][j] : table[i][j - 1];
        }
      }
    }
    std::string result;
    int i = firstLength;
    int j = secondLength;
    while (i > 0 && j > 0) {
      if (first[i - 1] == second[j - 1]) {
        result.push_back(first[i - 1]);
        i--;
        j--;
      } else if (table[i - 1][j] >= table[i][j - 1]) {
        result.push_back(first[--i]);
      } else {
        result.push_back(second[--j]);
      }
    }
    while (i > 0) result.push_back(first[--i]);
    while (j > 0) result.push_back(second[--j]);
    for (int index = static_cast<int>(result.size()) - 1; index >= 0; index--) {
      std::putchar(result[index]);
    }
    std::putchar('\n');
  }
  return 0;
}
