#include <cstdio>
#include <cstring>
#include <algorithm>
using namespace std;

#define MAX 55

int a[MAX][MAX][MAX];
int temp[MAX][MAX];
int colSum[MAX];

int main() {
  int t;
  scanf("%d", &t);
  while (t--) {
    int x, y, z;
    scanf("%d%d%d", &x, &y, &z);
    for (int i = 1; i <= x; i++)
      for (int j = 1; j <= y; j++)
        for (int k = 1; k <= z; k++)
          scanf("%d", &a[i][j][k]);

    int globalMax = -2000000000;
    int ansX1, ansY1, ansZ1, ansX2, ansY2, ansZ2;

    for (int x1 = 1; x1 <= x; x1++) {
      memset(temp, 0, sizeof(temp));
      for (int x2 = x1; x2 <= x; x2++) {
        for (int j = 1; j <= y; j++)
          for (int k = 1; k <= z; k++)
            temp[j][k] += a[x2][j][k];

        for (int y1 = 1; y1 <= y; y1++) {
          memset(colSum, 0, sizeof(colSum));
          for (int y2 = y1; y2 <= y; y2++) {
            int curSum = 0;
            int curStart = 1;
            for (int k = 1; k <= z; k++) {
              colSum[k] += temp[y2][k];
              curSum += colSum[k];
              if (curSum > globalMax) {
                globalMax = curSum;
                ansX1 = x1; ansY1 = y1; ansZ1 = curStart;
                ansX2 = x2; ansY2 = y2; ansZ2 = k;
              }
              if (curSum < 0) {
                curSum = 0;
                curStart = k + 1;
              }
            }
          }
        }
      }
    }

    printf("%d %d %d %d %d %d\n", ansX1, ansY1, ansZ1, ansX2, ansY2, ansZ2);
  }
  return 0;
}