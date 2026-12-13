#include <cstdio>
#include <vector>

namespace {

char inputBuffer[1 << 20];
char outputBuffer[1 << 20];

int findRoot(std::vector<int>& parent, int node) {
  int root = node;
  while (parent[root] != root) root = parent[root];
  while (parent[node] != root) {
    int next = parent[node];
    parent[node] = root;
    node = next;
  }
  return root;
}

}

int main() {
  std::setvbuf(stdin, inputBuffer, _IOFBF, sizeof inputBuffer);
  std::setvbuf(stdout, outputBuffer, _IOFBF, sizeof outputBuffer);
  int userCount, maxCommunity;
  if (std::scanf("%d %d", &userCount, &maxCommunity) != 2) return 0;
  std::vector<int> parent(userCount + 1), communitySize(userCount + 1, 1);
  for (int user = 0; user <= userCount; user++) parent[user] = user;
  int queryCount;
  if (std::scanf("%d", &queryCount) != 1) return 0;
  for (int query = 0; query < queryCount; query++) {
    char kind;
    if (std::scanf(" %c", &kind) != 1) return 0;
    if (kind == 'A') {
      int first, second;
      if (std::scanf("%d %d", &first, &second) != 2) return 0;
      int firstRoot = findRoot(parent, first);
      int secondRoot = findRoot(parent, second);
      if (firstRoot != secondRoot &&
          communitySize[firstRoot] + communitySize[secondRoot] <= maxCommunity) {
        if (communitySize[firstRoot] < communitySize[secondRoot]) {
          int swap = firstRoot;
          firstRoot = secondRoot;
          secondRoot = swap;
        }
        parent[secondRoot] = firstRoot;
        communitySize[firstRoot] += communitySize[secondRoot];
      }
    } else if (kind == 'E') {
      int first, second;
      if (std::scanf("%d %d", &first, &second) != 2) return 0;
      std::printf("%s\n", findRoot(parent, first) == findRoot(parent, second) ? "Yes" : "No");
    } else if (kind == 'S') {
      int user;
      if (std::scanf("%d", &user) != 1) return 0;
      std::printf("%d\n", communitySize[findRoot(parent, user)]);
    }
  }
  return 0;
}
