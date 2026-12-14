#include <cstdio>
#include <vector>

static void combine(int leftStatus, int leftRel, int rightStatus, int rightRel,
                    int &status, int &rel) {
  if (leftStatus == 0 || rightStatus == 0) {
    status = 1;
    rel = 0;
  } else if (leftStatus == 1 && rightStatus == 1) {
    status = 0;
    rel = 0;
  } else {
    status = -1;
    rel = (leftStatus == -1 ? leftRel : 0) + (rightStatus == -1 ? rightRel : 0);
  }
}

int main() {
  int h;
  if (std::scanf("%d", &h) != 1) return 0;
  int leafCount = 1 << h;
  std::vector<int> order(leafCount);
  for (int index = 0; index < leafCount; index++) {
    if (std::scanf("%d", &order[index]) != 1) return 0;
  }
  std::vector<int> status(2 * leafCount, -1);
  std::vector<int> rel(2 * leafCount, 0);
  for (int index = leafCount; index < 2 * leafCount; index++) rel[index] = 1;
  for (int index = leafCount - 1; index >= 1; index--) {
    rel[index] = rel[2 * index] + rel[2 * index + 1];
  }
  std::vector<int> savedStatus(h + 1);
  std::vector<int> savedRel(h + 1);
  for (int query = 0; query + 1 < leafCount; query++) {
    int leaf = leafCount + order[query] - 1;
    int node = leaf;
    int length = 0;
    while (true) {
      savedStatus[length] = status[node];
      savedRel[length] = rel[node];
      length++;
      if (node == 1) break;
      node /= 2;
    }
    int bestAnswer = 0;
    int bestRel = -1;
    for (int answer = 0; answer <= 1; answer++) {
      node = leaf;
      status[node] = answer;
      rel[node] = 0;
      while (node > 1) {
        int parent = node / 2;
        combine(status[2 * parent], rel[2 * parent],
                status[2 * parent + 1], rel[2 * parent + 1],
                status[parent], rel[parent]);
        node = parent;
      }
      if (rel[1] > bestRel) {
        bestRel = rel[1];
        bestAnswer = answer;
      }
      node = leaf;
      length = 0;
      while (true) {
        status[node] = savedStatus[length];
        rel[node] = savedRel[length];
        length++;
        if (node == 1) break;
        node /= 2;
      }
    }
    node = leaf;
    status[node] = bestAnswer;
    rel[node] = 0;
    while (node > 1) {
      int parent = node / 2;
      combine(status[2 * parent], rel[2 * parent],
              status[2 * parent + 1], rel[2 * parent + 1],
              status[parent], rel[parent]);
      node = parent;
    }
    std::printf("%d", bestAnswer);
    std::printf(query + 2 < leafCount ? " " : "\n");
  }
  return 0;
}
