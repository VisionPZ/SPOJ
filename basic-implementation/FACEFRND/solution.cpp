#include <cstdio>
#include <set>
#include <vector>

int main() {
  int friendCount;
  if (std::scanf("%d", &friendCount) != 1) return 0;
  std::set<int> direct;
  std::vector<std::vector<int>> lists(friendCount);
  for (int index = 0; index < friendCount; index++) {
    int id;
    int count;
    if (std::scanf("%d %d", &id, &count) != 2) return 0;
    direct.insert(id);
    lists[index].resize(count);
    for (int offset = 0; offset < count; offset++) {
      if (std::scanf("%d", &lists[index][offset]) != 1) return 0;
    }
  }
  std::set<int> friendsOfFriends;
  for (const std::vector<int> &list : lists) {
    for (int id : list) {
      if (direct.count(id) == 0) friendsOfFriends.insert(id);
    }
  }
  std::printf("%d\n", (int)friendsOfFriends.size());
  return 0;
}
