#include <cstdio>
#include <algorithm>

using namespace std;

typedef long long ll;

const ll INF = 1LL << 60;
const int MAXN = 50;
const ll MAXCOST = 100 * 1000000000LL + 1;

int N;

void minPlusMultiply(ll A[MAXN][MAXN], ll B[MAXN][MAXN], ll C[MAXN][MAXN]) {
  ll tmp[MAXN][MAXN];
  for (int i = 0; i < N; i++) {
    for (int j = 0; j < N; j++) {
      ll best = INF;
      for (int k = 0; k < N; k++) {
        ll val = A[i][k] + B[k][j];
        if (val < best) best = val;
      }
      tmp[i][j] = best;
    }
  }
  for (int i = 0; i < N; i++)
    for (int j = 0; j < N; j++)
      C[i][j] = tmp[i][j];
}

void minPlusPower(ll base[MAXN][MAXN], int exp, ll result[MAXN][MAXN]) {
  ll cur[MAXN][MAXN];
  for (int i = 0; i < N; i++)
    for (int j = 0; j < N; j++)
      cur[i][j] = base[i][j];
  bool started = false;
  while (exp > 0) {
    if (exp & 1) {
      if (!started) {
        for (int i = 0; i < N; i++)
          for (int j = 0; j < N; j++)
            result[i][j] = cur[i][j];
        started = true;
      } else {
        minPlusMultiply(result, cur, result);
      }
    }
    minPlusMultiply(cur, cur, cur);
    exp >>= 1;
  }
}

void floydWarshall(ll dist[MAXN][MAXN]) {
  for (int k = 0; k < N; k++)
    for (int i = 0; i < N; i++)
      for (int j = 0; j < N; j++)
        if (dist[i][k] + dist[k][j] < dist[i][j])
          dist[i][j] = dist[i][k] + dist[k][j];
}

ll matA[MAXN][MAXN];
ll matPower[MAXN][MAXN];
ll matFW[MAXN][MAXN];
ll matAns[MAXN][MAXN];

int main() {
  int T;
  scanf("%d", &T);
  for (int testCase = 1; testCase <= T; testCase++) {
    int K;
    scanf("%d %d", &K, &N);
    for (int i = 0; i < N; i++) {
      for (int j = 0; j < N; j++) {
        scanf("%lld", &matA[i][j]);
      }
    }
    if (K == 0) {
      for (int i = 0; i < N; i++) {
        for (int j = 0; j < N; j++) {
          matAns[i][j] = matA[i][j];
        }
      }
    } else {
      minPlusPower(matA, K, matPower);
      for (int i = 0; i < N; i++) {
        for (int j = 0; j < N; j++) {
          matFW[i][j] = matA[i][j];
        }
        matFW[i][i] = 0;
      }
      floydWarshall(matFW);
      minPlusMultiply(matPower, matFW, matAns);
    }
    printf("Region #%d:\n", testCase);
    for (int i = 0; i < N; i++) {
      for (int j = 0; j < N - 1; j++) {
        printf("%lld ", matAns[i][j]);
      }
      printf("%lld\n", matAns[i][N - 1]);
    }
    printf("\n");
  }
  return 0;
}