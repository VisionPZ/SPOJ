#include <algorithm>
#include <cmath>
#include <cstdio>

namespace {

constexpr int kMaxN = 50000;

struct Query {
  int left;
  int right;
  int id;
};

int values[kMaxN + 1];
int prefix[kMaxN + 1];
int answer[kMaxN];
int firstPos[2 * kMaxN + 3];
int lastPos[2 * kMaxN + 3];
int firstLeft[2 * kMaxN + 3];
int firstSeen[2 * kMaxN + 3];
int stampMark[2 * kMaxN + 3];
int touchedValues[kMaxN + 1];
int leftValues[kMaxN + 1];
Query queries[kMaxN];
int offset = 0;

int bruteForce(int left, int right, int mark) {
  int best = 0;
  for (int i = left; i <= right; i++) {
    int v = prefix[i] + offset;
    if (stampMark[v] != mark) {
      stampMark[v] = mark;
      firstSeen[v] = i;
    } else {
      int length = i - firstSeen[v];
      if (length > best) best = length;
    }
  }
  return best;
}

}

int main() {
  int n = 0;
  int m = 0;
  if (std::scanf("%d %d", &n, &m) != 2) return 0;
  for (int i = 1; i <= n; i++) {
    if (std::scanf("%d", &values[i]) != 1) return 0;
  }
  prefix[0] = 0;
  for (int i = 1; i <= n; i++) prefix[i] = prefix[i - 1] + values[i];
  offset = n;
  const int valueCount = 2 * n + 1;
  for (int i = 0; i < valueCount; i++) {
    firstPos[i] = -1;
    lastPos[i] = -1;
    firstLeft[i] = -1;
    stampMark[i] = 0;
  }
  for (int i = 0; i < m; i++) {
    int l = 0;
    int r = 0;
    if (std::scanf("%d %d", &l, &r) != 2) return 0;
    queries[i] = Query{l - 1, r, i};
  }
  const int blockSize = std::max(
      1, static_cast<int>(static_cast<double>(n) /
                          std::sqrt(static_cast<double>(std::max(m, 1)))));
  std::sort(queries, queries + m, [blockSize](const Query& a, const Query& b) {
    int blockA = a.left / blockSize;
    int blockB = b.left / blockSize;
    if (blockA != blockB) return blockA < blockB;
    return a.right < b.right;
  });
  int currentBlock = -1;
  int blockEnd = 0;
  int currentRight = 0;
  int suffixBest = 0;
  int touchedCount = 0;
  for (int qi = 0; qi < m; qi++) {
    const Query& q = queries[qi];
    int block = q.left / blockSize;
    if (block != currentBlock) {
      for (int t = 0; t < touchedCount; t++) {
        firstPos[touchedValues[t]] = -1;
        lastPos[touchedValues[t]] = -1;
      }
      touchedCount = 0;
      currentBlock = block;
      blockEnd = std::min(n, block * blockSize + blockSize - 1);
      currentRight = blockEnd;
      suffixBest = 0;
    }
    if (q.right <= blockEnd) {
      answer[q.id] = bruteForce(q.left, q.right, q.id + 1);
      continue;
    }
    while (currentRight < q.right) {
      currentRight++;
      int v = prefix[currentRight] + offset;
      if (firstPos[v] == -1) {
        firstPos[v] = currentRight;
        touchedValues[touchedCount++] = v;
      }
      lastPos[v] = currentRight;
      int length = lastPos[v] - firstPos[v];
      if (length > suffixBest) suffixBest = length;
    }
    int best = suffixBest;
    int leftCount = 0;
    for (int i = q.left; i <= blockEnd; i++) {
      int v = prefix[i] + offset;
      if (firstLeft[v] == -1) {
        firstLeft[v] = i;
        leftValues[leftCount++] = v;
        if (lastPos[v] != -1) {
          int length = lastPos[v] - i;
          if (length > best) best = length;
        }
      } else {
        int length = i - firstLeft[v];
        if (length > best) best = length;
      }
    }
    for (int t = 0; t < leftCount; t++) firstLeft[leftValues[t]] = -1;
    answer[q.id] = best;
  }
  for (int i = 0; i < m; i++) std::printf("%d\n", answer[i]);
  return 0;
}
