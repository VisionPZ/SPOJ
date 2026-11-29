#include <bits/stdc++.h>
using namespace std;

const int infiniteLabel = 1000000000;
const size_t flushBlockBytes = 1 << 18;

struct InputData {
  string content;
  size_t position;
  InputData() : position(0) {
    char chunk[1 << 16];
    size_t received;
    while ((received = fread(chunk, 1, sizeof(chunk), stdin)) > 0) content.append(chunk, received);
  }
  int nextInt() {
    while (position < content.size() && (content[position] < '0' || content[position] > '9') && content[position] != '-') ++position;
    int sign = 1;
    if (position < content.size() && content[position] == '-') { sign = -1; ++position; }
    int value = 0;
    while (position < content.size() && content[position] >= '0' && content[position] <= '9') {
      value = value * 10 + (int(content[position]) - 48);
      ++position;
    }
    return value * sign;
  }
};

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  InputData inputData;
  string outputBuffer;
  const int caseCount = inputData.nextInt();
  for (int caseIndex = 0; caseIndex < caseCount; ++caseIndex) {
    const int coverSize = inputData.nextInt();
    const int vertexCount = inputData.nextInt();
    const int edgeCount = inputData.nextInt();
    vector<int> vertexCost(vertexCount);
    for (int vertex = 0; vertex < vertexCount; ++vertex) vertexCost[vertex] = inputData.nextInt();

    vector<vector<int>> adjacency(vertexCount);
    for (int edgeIndex = 0; edgeIndex < edgeCount; ++edgeIndex) {
      const int startVertex = inputData.nextInt() - 1;
      const int endVertex = inputData.nextInt() - 1;
      adjacency[startVertex].push_back(endVertex);
    }
    for (int vertex = 0; vertex < vertexCount; ++vertex) {
      auto &list = adjacency[vertex];
      sort(list.begin(), list.end());
      list.erase(unique(list.begin(), list.end()), list.end());
    }

    vector<int> leftByCost(vertexCount), rightByCost(vertexCount);
    for (int vertex = 0; vertex < vertexCount; ++vertex) {
      leftByCost[vertex] = vertex;
      rightByCost[vertex] = vertex;
    }
    sort(leftByCost.begin(), leftByCost.end(), [&](int first, int second) {
      if (vertexCost[first] != vertexCost[second]) return vertexCost[first] < vertexCost[second];
      return first < second;
    });
    sort(rightByCost.begin(), rightByCost.end(), [&](int first, int second) {
      if (vertexCost[first] != vertexCost[second]) return vertexCost[first] < vertexCost[second];
      return first < second;
    });

    vector<int> leftMatch(vertexCount, -1), rightMatch(vertexCount, -1);
    vector<int> leftLabel(vertexCount), rightLabel(vertexCount);
    vector<int> rightFromLeft(vertexCount), leftFromRight(vertexCount);
    vector<int> queueNodes(vertexCount * 2);
    long long totalCost = 0;
    bool possible = true;

    for (int unit = 0; unit < coverSize; ++unit) {
      int minimumFreeRight = infiniteLabel;
      for (int right : rightByCost) {
        if (rightMatch[right] == -1) { minimumFreeRight = vertexCost[right]; break; }
      }
      if (minimumFreeRight == infiniteLabel) { possible = false; break; }

      fill(leftLabel.begin(), leftLabel.end(), infiniteLabel);
      fill(rightLabel.begin(), rightLabel.end(), infiniteLabel);
      long long bestCost = (long long)4 * infiniteLabel;
      vector<pair<int, int>> bestPath;
      int bestStart = -1, bestEnd = -1;

      for (int source : leftByCost) {
        if (leftMatch[source] != -1) continue;
        const int sourceCost = vertexCost[source];
        if ((long long)sourceCost + minimumFreeRight >= bestCost) break;
        if (leftLabel[source] < infiniteLabel) continue;

        leftLabel[source] = sourceCost;
        int queueHead = 0, queueTail = 0;
        queueNodes[queueTail++] = source;
        int bestRightCost = infiniteLabel;
        int bestRight = -1;

        while (queueHead < queueTail) {
          const int node = queueNodes[queueHead++];
          if (node < vertexCount) {
            for (int right : adjacency[node]) {
              if (rightLabel[right] > sourceCost) {
                rightLabel[right] = sourceCost;
                rightFromLeft[right] = node;
                queueNodes[queueTail++] = vertexCount + right;
              }
              if (rightMatch[right] == -1 && vertexCost[right] < bestRightCost) {
                bestRightCost = vertexCost[right];
                bestRight = right;
              }
            }
          } else {
            const int right = node - vertexCount;
            const int matchedLeft = rightMatch[right];
            if (matchedLeft != -1 && leftLabel[matchedLeft] > sourceCost) {
              leftLabel[matchedLeft] = sourceCost;
              leftFromRight[matchedLeft] = right;
              queueNodes[queueTail++] = matchedLeft;
            }
          }
        }

        if (bestRight != -1 && (long long)sourceCost + bestRightCost < bestCost) {
          bestCost = (long long)sourceCost + bestRightCost;
          bestStart = source;
          bestEnd = bestRight;
          vector<pair<int, int>> path;
          int currentRight = bestRight;
          while (true) {
            const int left = rightFromLeft[currentRight];
            path.push_back(make_pair(left, currentRight));
            if (leftMatch[left] == -1) break;
            currentRight = leftFromRight[left];
          }
          reverse(path.begin(), path.end());
          bestPath = path;
        }
      }

      if (bestStart == -1) { possible = false; break; }
      for (const auto &pairValue : bestPath) {
        leftMatch[pairValue.first] = pairValue.second;
        rightMatch[pairValue.second] = pairValue.first;
      }
      totalCost += bestCost;
    }

    if (possible) {
      outputBuffer += to_string(totalCost);
      outputBuffer += '\n';
    } else {
      outputBuffer += "NONE\n";
    }
    if (outputBuffer.size() >= flushBlockBytes) {
      fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
      outputBuffer.clear();
    }
  }
  fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
  outputBuffer.clear();
  return 0;
}
