#include <cstdio>
#include <cmath>
#include <algorithm>
using namespace std;

const double PI = acos(-1.0);

double sinTable[1000002], cosTable[1000002];
int bestX[20];
double bestApprox[20];

double pairAmp(int f2, int f3, double R) {
  if (f2 == 0 && f3 == 0) return 2.0 * fabs(sin(R / 2.0));
  if (f2 == 1 && f3 == 1) return 2.0 * fabs(cos(R / 2.0));
  return sqrt(2.0 + 2.0 * sin(R));
}

int main() {
  for (int i = 1; i <= 1000000; i++) {
    sinTable[i] = sin((double)i);
    cosTable[i] = cos((double)i);
  }
  int caseCount; scanf("%d", &caseCount);
  while (caseCount--) {
  char buf[8];
  scanf("%s", buf); int f1 = buf[0] == 's' ? 0 : 1;
  scanf("%s", buf); int f2 = buf[0] == 's' ? 0 : 1;
  scanf("%s", buf); int f3 = buf[0] == 's' ? 0 : 1;
  scanf("%s", buf); int dir = buf[0] == 'm' && buf[1] == 'a' ? 0 : 1;
  int S; scanf("%d", &S);

  double *v1 = f1 == 0 ? sinTable : cosTable;
  double *v2 = f2 == 0 ? sinTable : cosTable;
  double *v3 = f3 == 0 ? sinTable : cosTable;

  int sign = dir == 0 ? 1 : -1;
  int nBest = 0;

  for (int x = 1; x <= S - 2; x++) {
    int R = S - x;
    if (R < 2) continue;
    double a = v1[x] + sign * pairAmp(f2, f3, R);
    int pos = nBest;
    for (int i = 0; i < nBest; i++) {
      if ((sign == 1 && a > bestApprox[i]) || (sign == -1 && a < bestApprox[i])) {
        pos = i; break;
      }
    }
    if (pos < 20) {
      if (nBest < 20) nBest++;
      for (int i = nBest - 1; i > pos; i--) {
        bestX[i] = bestX[i - 1];
        bestApprox[i] = bestApprox[i - 1];
      }
      bestX[pos] = x;
      bestApprox[pos] = a;
    }
  }

  double best = dir == 0 ? -1e100 : 1e100;

  for (int t = 0; t < nBest; t++) {
    int x = bestX[t];
    int R = S - x;
    for (int y = 1; y <= R - 1; y++) {
      int z = R - y;
      double val = v1[x] + v2[y] + v3[z];
      if (dir == 0) { if (val > best) best = val; }
      else { if (val < best) best = val; }
    }
  }

  printf("%.10lf\n", best);
  }
  return 0;
}