#include <cstdio>
#include <string>
#include <vector>

namespace {

const size_t chunkSize = 1 << 20;

bool readInt(const std::string& data, size_t& position, int& value) {
  size_t length = data.size();
  while (position < length && (data[position] < '0' || data[position] > '9')
         && data[position] != '-') {
    position++;
  }
  if (position >= length) return false;
  bool negative = false;
  if (data[position] == '-') {
    negative = true;
    position++;
  }
  int parsed = 0;
  while (position < length && data[position] >= '0' && data[position] <= '9') {
    parsed = parsed * 10 + (data[position] - '0');
    position++;
  }
  value = negative ? -parsed : parsed;
  return true;
}

int findRoot(std::vector<int>& parent, int node) {
  while (parent[node] != node) {
    parent[node] = parent[parent[node]];
    node = parent[node];
  }
  return node;
}

}

int main() {
  std::string inputData;
  char chunk[chunkSize];
  size_t got = 0;
  while ((got = std::fread(chunk, 1, chunkSize, stdin)) > 0) inputData.append(chunk, got);
  size_t position = 0;
  int caseCount = 0;
  if (!readInt(inputData, position, caseCount)) return 0;
  std::vector<int> degree;
  std::vector<int> parent;
  std::vector<char> output;
  for (int caseIndex = 1; caseIndex <= caseCount; caseIndex++) {
    int nodeCount = 0;
    int edgeCount = 0;
    if (!readInt(inputData, position, nodeCount)
        || !readInt(inputData, position, edgeCount)) return 0;
    if (nodeCount < 0 || edgeCount < 0) return 0;
    degree.assign(nodeCount + 1, 0);
    parent.resize(nodeCount + 1);
    for (int node = 0; node <= nodeCount; node++) parent[node] = node;
    bool valid = nodeCount >= 1;
    for (int edge = 0; edge < edgeCount; edge++) {
      int first = 0;
      int second = 0;
      if (!readInt(inputData, position, first)
          || !readInt(inputData, position, second)) return 0;
      if (first < 1 || first > nodeCount || second < 1 || second > nodeCount) {
        valid = false;
        continue;
      }
      degree[first]++;
      degree[second]++;
      int firstRoot = findRoot(parent, first);
      int secondRoot = findRoot(parent, second);
      if (firstRoot != secondRoot) parent[firstRoot] = secondRoot;
    }
    int componentCount = 0;
    for (int node = 1; node <= nodeCount; node++) {
      if (findRoot(parent, node) == node) componentCount++;
    }
    int branchCount = 0;
    int maxDegree = 0;
    for (int node = 1; node <= nodeCount; node++) {
      if (degree[node] > 2) branchCount++;
      if (degree[node] > maxDegree) maxDegree = degree[node];
    }
    const char* label = "NotValid";
    int labelLength = 8;
    if (valid && componentCount == 1 && edgeCount == nodeCount - 1) {
      if (branchCount == 0) {
        label = "I";
        labelLength = 1;
      } else if (branchCount == 1 && maxDegree == 3) {
        label = "Y";
        labelLength = 1;
      } else if (branchCount == 1 && maxDegree == 4) {
        label = "X";
        labelLength = 1;
      }
    }
    char prefix[32];
    int prefixLength = std::snprintf(prefix, sizeof(prefix), "Case %d: ", caseIndex);
    for (int index = 0; index < prefixLength; index++) output.push_back(prefix[index]);
    for (int index = 0; index < labelLength; index++) output.push_back(label[index]);
    output.push_back('\n');
  }
  if (!output.empty()) std::fwrite(output.data(), 1, output.size(), stdout);
  return 0;
}
