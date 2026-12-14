#include <algorithm>
#include <cstdio>

static const int maxLength = 1005;
static const int alphabet = 26;
static const int infinity = 1000000000;

static char voki[maxLength];
static char toki[maxLength];
static int nextPosition[maxLength][alphabet];
static int below[maxLength];
static int current[maxLength];

int main() {
  if (std::scanf("%1000s", voki) != 1) return 0;
  if (std::scanf("%1000s", toki) != 1) return 0;
  int vokiLength = 0;
  while (voki[vokiLength] != '\0') vokiLength++;
  int tokiLength = 0;
  while (toki[tokiLength] != '\0') tokiLength++;
  for (int character = 0; character < alphabet; character++)
    nextPosition[tokiLength][character] = tokiLength;
  for (int position = tokiLength - 1; position >= 0; position--) {
    for (int character = 0; character < alphabet; character++)
      nextPosition[position][character] = nextPosition[position + 1][character];
    nextPosition[position][toki[position] - 'a'] = position;
  }
  for (int position = 0; position <= tokiLength; position++) below[position] = infinity;
  for (int index = vokiLength - 1; index >= 0; index--) {
    const int character = voki[index] - 'a';
    for (int position = tokiLength; position >= 0; position--) {
      const int match = nextPosition[position][character];
      const int used = (match == tokiLength) ? 1 : 1 + below[match + 1];
      current[position] = std::min(below[position], used);
    }
    for (int position = 0; position <= tokiLength; position++) below[position] = current[position];
  }
  std::printf("%d\n", below[0]);
  return 0;
}
