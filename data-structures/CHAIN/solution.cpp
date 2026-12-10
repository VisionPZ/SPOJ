#include <cstdio>
#include <vector>

static const int bufferSize = 1 << 16;
static char inputBuffer[bufferSize];
static int inputLength;
static int inputPosition;

static bool readInt(int &value) {
  while (true) {
    if (inputPosition == inputLength) {
      inputLength = static_cast<int>(std::fread(inputBuffer, 1, bufferSize, stdin));
      inputPosition = 0;
      if (inputLength == 0) return false;
    }
    if (inputBuffer[inputPosition] > ' ') break;
    inputPosition++;
  }
  value = 0;
  while (true) {
    if (inputPosition == inputLength) {
      inputLength = static_cast<int>(std::fread(inputBuffer, 1, bufferSize, stdin));
      inputPosition = 0;
      if (inputLength == 0) return true;
    }
    const char current = inputBuffer[inputPosition];
    if (current <= ' ') {
      inputPosition++;
      return true;
    }
    value = value * 10 + (current - '0');
    inputPosition++;
  }
}

struct WeightedDisjointSet {
  std::vector<int> parent;
  std::vector<int> size;
  std::vector<int> relation;

  explicit WeightedDisjointSet(int count)
      : parent(count + 1), size(count + 1, 1), relation(count + 1, 0) {
    for (int node = 1; node <= count; node++) parent[node] = node;
  }

  int find(int node) {
    if (parent[node] == node) return node;
    const int root = find(parent[node]);
    relation[node] = (relation[node] + relation[parent[node]]) % 3;
    parent[node] = root;
    return root;
  }
};

int main() {
  int blockCount;
  if (!readInt(blockCount)) return 0;
  for (int block = 0; block < blockCount; block++) {
    int animalCount, pieceCount;
    readInt(animalCount);
    readInt(pieceCount);
    WeightedDisjointSet sets(animalCount);
    int falseCount = 0;
    for (int piece = 0; piece < pieceCount; piece++) {
      int kind, first, second;
      readInt(kind);
      readInt(first);
      readInt(second);
      if (first > animalCount || second > animalCount) {
        falseCount++;
        continue;
      }
      const int firstRoot = sets.find(first);
      const int secondRoot = sets.find(second);
      const int firstRelation = sets.relation[first];
      const int secondRelation = sets.relation[second];
      if (firstRoot == secondRoot) {
        const int difference = (firstRelation - secondRelation + 3) % 3;
        const int wanted = (kind == 1) ? 0 : 1;
        if (difference != wanted) falseCount++;
        continue;
      }
      const int target = (kind == 1)
          ? (secondRelation - firstRelation + 3) % 3
          : (secondRelation + 1 - firstRelation + 3) % 3;
      if (sets.size[firstRoot] < sets.size[secondRoot]) {
        sets.parent[firstRoot] = secondRoot;
        sets.relation[firstRoot] = target;
        sets.size[secondRoot] += sets.size[firstRoot];
      } else {
        sets.parent[secondRoot] = firstRoot;
        sets.relation[secondRoot] = (3 - target) % 3;
        sets.size[firstRoot] += sets.size[secondRoot];
      }
    }
    std::printf("%d\n", falseCount);
  }
  return 0;
}
