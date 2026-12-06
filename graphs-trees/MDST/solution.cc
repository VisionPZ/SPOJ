#include <cstdio>
#include <cstring>
#include <algorithm>
using namespace std;

const int MAX_NODES = 1001;
const int INFINITY = 100000000;

int nodeCount;
int graph[MAX_NODES][MAX_NODES];
int dist[MAX_NODES][MAX_NODES];
int convexStack[MAX_NODES];
int sortedNodes[MAX_NODES];
int sortRoot;

bool compareByDist(const int first, const int second) {
  return dist[sortRoot][first] < dist[sortRoot][second];
}

void solveCase() {
  scanf("%d", &nodeCount);
  for (int nodeIndex = 1; nodeIndex <= nodeCount; ++nodeIndex) {
    for (int otherIndex = 1; otherIndex <= nodeCount; ++otherIndex) {
      graph[nodeIndex][otherIndex] = 0;
      dist[nodeIndex][otherIndex] = INFINITY;
    }
    dist[nodeIndex][nodeIndex] = 0;
  }
  for (int lineIndex = 1; lineIndex <= nodeCount; ++lineIndex) {
    int vertexLabel;
    int degree;
    scanf("%d%d", &vertexLabel, &degree);
    while (degree--) {
      int neighbor;
      scanf("%d", &neighbor);
      graph[vertexLabel][neighbor] = 1;
      graph[neighbor][vertexLabel] = 1;
      dist[vertexLabel][neighbor] = 1;
      dist[neighbor][vertexLabel] = 1;
    }
  }
  if (nodeCount == 1) {
    printf("0\n");
    return;
  }
  for (int middleIndex = 1; middleIndex <= nodeCount; ++middleIndex) {
    for (int sourceIndex = 1; sourceIndex <= nodeCount; ++sourceIndex) {
      int sourceMid = dist[sourceIndex][middleIndex];
      for (int targetIndex = 1; targetIndex <= nodeCount; ++targetIndex) {
        int candidate = sourceMid + dist[middleIndex][targetIndex];
        if (candidate < dist[sourceIndex][targetIndex]) {
          dist[sourceIndex][targetIndex] = candidate;
        }
      }
    }
  }
  int bestDiameter = INFINITY;
  for (int nodeIndex = 1; nodeIndex <= nodeCount; ++nodeIndex) {
    sortedNodes[nodeIndex - 1] = nodeIndex;
  }
  for (int firstNode = 1; firstNode < nodeCount; ++firstNode) {
    sortRoot = firstNode;
    sort(sortedNodes, sortedNodes + nodeCount, compareByDist);
    for (int secondNode = firstNode + 1; secondNode <= nodeCount; ++secondNode) {
      if (!graph[firstNode][secondNode]) {
        continue;
      }
      int stackSize = 0;
      for (int nodePos = 0; nodePos < nodeCount; ++nodePos) {
        int currentNode = sortedNodes[nodePos];
        while (stackSize > 0 && dist[secondNode][convexStack[stackSize - 1]] <= dist[secondNode][currentNode]) {
          --stackSize;
        }
        if (stackSize > 0 && dist[firstNode][convexStack[stackSize - 1]] == dist[firstNode][currentNode] && dist[secondNode][convexStack[stackSize - 1]] >= dist[secondNode][currentNode]) {
          continue;
        }
        convexStack[stackSize] = currentNode;
        ++stackSize;
      }
      int allOnV = 2 * dist[secondNode][convexStack[0]];
      if (allOnV < bestDiameter) {
        bestDiameter = allOnV;
      }
      int allOnU = 2 * dist[firstNode][convexStack[stackSize - 1]];
      if (allOnU < bestDiameter) {
        bestDiameter = allOnU;
      }
      for (int splitPos = 1; splitPos < stackSize; ++splitPos) {
        int candidateDiameter = 1 + dist[firstNode][convexStack[splitPos - 1]] + dist[secondNode][convexStack[splitPos]];
        if (candidateDiameter < bestDiameter) {
          bestDiameter = candidateDiameter;
        }
      }
    }
  }
  printf("%d\n", bestDiameter);
}

int main() {
  int testCases;
  scanf("%d", &testCases);
  while (testCases--) {
    solveCase();
  }
  return 0;
}