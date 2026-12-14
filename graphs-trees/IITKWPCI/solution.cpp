#include <algorithm>
#include <cstdio>
#include <vector>

struct DisjointSet {
  std::vector<int> parent;
  std::vector<int> componentSize;

  explicit DisjointSet(int elementCount)
      : parent(elementCount + 1), componentSize(elementCount + 1, 1) {
    for (int element = 1; element <= elementCount; element++) parent[element] = element;
  }

  int find(int element) {
    int root = element;
    while (parent[root] != root) root = parent[root];
    while (parent[element] != root) {
      int next = parent[element];
      parent[element] = root;
      element = next;
    }
    return root;
  }

  void unite(int first, int second) {
    int firstRoot = find(first);
    int secondRoot = find(second);
    if (firstRoot == secondRoot) return;
    if (componentSize[firstRoot] < componentSize[secondRoot]) std::swap(firstRoot, secondRoot);
    parent[secondRoot] = firstRoot;
    componentSize[firstRoot] += componentSize[secondRoot];
  }
};

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount-- > 0) {
    int positionCount, pairCount;
    if (std::scanf("%d %d", &positionCount, &pairCount) != 2) return 0;
    std::vector<int> valueAt(positionCount + 1);
    for (int position = 1; position <= positionCount; position++) {
      if (std::scanf("%d", &valueAt[position]) != 1) return 0;
    }
    DisjointSet groups(positionCount);
    for (int pairIndex = 0; pairIndex < pairCount; pairIndex++) {
      int firstPosition, secondPosition;
      if (std::scanf("%d %d", &firstPosition, &secondPosition) != 2) return 0;
      groups.unite(firstPosition, secondPosition);
    }
    std::vector<std::vector<int>> positionsOfRoot(positionCount + 1);
    for (int position = 1; position <= positionCount; position++) {
      positionsOfRoot[groups.find(position)].push_back(position);
    }
    std::vector<int> answer(positionCount + 1);
    for (int root = 1; root <= positionCount; root++) {
      if (positionsOfRoot[root].empty()) continue;
      std::vector<int> valuesInComponent;
      valuesInComponent.reserve(positionsOfRoot[root].size());
      for (int position : positionsOfRoot[root]) valuesInComponent.push_back(valueAt[position]);
      std::sort(valuesInComponent.begin(), valuesInComponent.end());
      for (std::size_t index = 0; index < positionsOfRoot[root].size(); index++) {
        answer[positionsOfRoot[root][index]] = valuesInComponent[index];
      }
    }
    for (int position = 1; position <= positionCount; position++) {
      std::printf("%d%c", answer[position], position == positionCount ? '\n' : ' ');
    }
  }
  return 0;
}
