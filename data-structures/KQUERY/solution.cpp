#include <algorithm>
#include <cstdio>
#include <vector>

struct Element {
  int value;
  int position;
};

struct Query {
  int left;
  int right;
  int threshold;
  int index;
};

int tree[30001];
int size;

void add(int position) {
  for (; position <= size; position += position & -position) tree[position]++;
}

int prefix(int position) {
  int total = 0;
  for (; position > 0; position -= position & -position)
    total += tree[position];
  return total;
}

int main() {
  static char inputBuffer[1 << 20];
  static char outputBuffer[1 << 20];
  std::setvbuf(stdin, inputBuffer, _IOFBF, sizeof inputBuffer);
  std::setvbuf(stdout, outputBuffer, _IOFBF, sizeof outputBuffer);
  if (std::scanf("%d", &size) != 1) return 0;
  std::vector<Element> elements(size);
  for (int index = 0; index < size; index++) {
    if (std::scanf("%d", &elements[index].value) != 1) return 0;
    elements[index].position = index + 1;
  }
  int queryCount;
  if (std::scanf("%d", &queryCount) != 1) return 0;
  std::vector<Query> queries(queryCount);
  for (int index = 0; index < queryCount; index++) {
    if (std::scanf("%d %d %d", &queries[index].left, &queries[index].right,
                   &queries[index].threshold) != 3)
      return 0;
    queries[index].index = index;
  }
  std::sort(elements.begin(), elements.end(),
            [](const Element &first, const Element &second) {
              return first.value > second.value;
            });
  std::sort(queries.begin(), queries.end(),
            [](const Query &first, const Query &second) {
              return first.threshold > second.threshold;
            });
  std::vector<int> answers(queryCount);
  int pointer = 0;
  for (const Query &query : queries) {
    while (pointer < size && elements[pointer].value > query.threshold) {
      add(elements[pointer].position);
      pointer++;
    }
    answers[query.index] = prefix(query.right) - prefix(query.left - 1);
  }
  for (int index = 0; index < queryCount; index++)
    std::printf("%d\n", answers[index]);
  return 0;
}
