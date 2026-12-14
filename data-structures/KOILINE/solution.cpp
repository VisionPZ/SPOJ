#include <algorithm>
#include <cstdio>
#include <vector>

int main() {
  int personCount;
  if (std::scanf("%d", &personCount) != 1) return 0;
  std::vector<int> heights(personCount);
  for (int index = 0; index < personCount; index++) {
    if (std::scanf("%d", &heights[index]) != 1) return 0;
  }
  std::vector<int> rankInFront(personCount);
  for (int index = 0; index < personCount; index++) {
    if (std::scanf("%d", &rankInFront[index]) != 1) return 0;
  }

  std::vector<int> sortedHeights(heights);
  std::sort(sortedHeights.begin(), sortedHeights.end());
  std::vector<int> distinctHeights;
  std::vector<int> multiplicities;
  for (int height : sortedHeights) {
    if (distinctHeights.empty() || distinctHeights.back() != height) {
      distinctHeights.push_back(height);
      multiplicities.push_back(1);
    } else {
      multiplicities.back()++;
    }
  }
  int distinctCount = static_cast<int>(distinctHeights.size());
  std::vector<int> fenwick(distinctCount + 1, 0);
  for (int index = 1; index <= distinctCount; index++) {
    fenwick[index] = multiplicities[index - 1];
  }
  for (int index = 1; index <= distinctCount; index++) {
    int parent = index + (index & -index);
    if (parent <= distinctCount) fenwick[parent] += fenwick[index];
  }

  int highestStep = 1;
  while (highestStep * 2 <= distinctCount) highestStep *= 2;
  std::vector<int> answer(personCount);
  for (int position = personCount - 1; position >= 0; position--) {
    int order = rankInFront[position] + 1;
    int valueIndex = 0;
    for (int step = highestStep; step > 0; step >>= 1) {
      int next = valueIndex + step;
      if (next <= distinctCount && fenwick[next] < order) {
        valueIndex = next;
        order -= fenwick[next];
      }
    }
    int chosenIndex = valueIndex + 1;
    answer[position] = distinctHeights[chosenIndex - 1];
    for (int index = chosenIndex; index <= distinctCount; index += index & -index) {
      fenwick[index]--;
    }
  }
  for (int position = 0; position < personCount; position++) {
    std::printf("%d\n", answer[position]);
  }
  return 0;
}
