#include <cstdio>
#include <cstring>
#include <algorithm>
using namespace std;

int previousRow[6110];
int currentRow[6110];
char input[6110];

int main() {
  int testCases;
  scanf("%d", &testCases);
  while (testCases--) {
    scanf("%s", input);
    int stringLength = strlen(input);
    for (int revIndex = 0; revIndex <= stringLength; ++revIndex) {
      previousRow[revIndex] = 0;
    }
    for (int strIndex = 1; strIndex <= stringLength; ++strIndex) {
      for (int revIndex = 1; revIndex <= stringLength; ++revIndex) {
        if (input[strIndex - 1] == input[stringLength - revIndex]) {
          currentRow[revIndex] = previousRow[revIndex - 1] + 1;
        } else {
          currentRow[revIndex] = max(currentRow[revIndex - 1], previousRow[revIndex]);
        }
      }
      swap(previousRow, currentRow);
    }
    int longestCommon = previousRow[stringLength];
    printf("%d\n", stringLength - longestCommon);
  }
  return 0;
}