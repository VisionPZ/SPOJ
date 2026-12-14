#include <cstdio>

namespace {

const int MAXN = 200005;
const int NEG = -2147483647;

int nodeCount;
int crowdedLimit;
int crowdedCount;
bool crowded[MAXN];
bool removed[MAXN];

int head[MAXN];
int edgeTo[2 * MAXN];
int edgeWeight[2 * MAXN];
int edgeNext[2 * MAXN];
int edgeTotal;

void addEdge(int from, int to, int weight) {
    edgeTo[edgeTotal] = to;
    edgeWeight[edgeTotal] = weight;
    edgeNext[edgeTotal] = head[from];
    head[from] = edgeTotal;
    edgeTotal++;
}

int parent[MAXN];
int subtreeSize[MAXN];
int order[MAXN];

struct PathEntry {
    int count;
    int sum;
    int component;
};

PathEntry pathList[MAXN];
PathEntry sortedPaths[MAXN];
int countBucket[MAXN];

int prefixBestSum[MAXN];
int prefixBestComponent[MAXN];
int prefixSecondSum[MAXN];
int prefixSecondComponent[MAXN];

int stackNode[MAXN];
int stackParent[MAXN];
int stackCount[MAXN];
int stackSum[MAXN];

int componentStack[MAXN];

int answer;

int findCentroid(int start) {
    int total = 0;
    parent[start] = 0;
    order[total++] = start;
    for (int index = 0; index < total; index++) {
        int node = order[index];
        for (int edge = head[node]; edge != -1; edge = edgeNext[edge]) {
            int next = edgeTo[edge];
            if (next == parent[node] || removed[next]) continue;
            parent[next] = node;
            order[total++] = next;
        }
    }
    for (int index = total - 1; index >= 0; index--) {
        int node = order[index];
        int size = 1;
        for (int edge = head[node]; edge != -1; edge = edgeNext[edge]) {
            int next = edgeTo[edge];
            if (next == parent[node] || removed[next]) continue;
            size += subtreeSize[next];
        }
        subtreeSize[node] = size;
    }
    int centroid = start;
    for (;;) {
        int heavy = -1;
        for (int edge = head[centroid]; edge != -1; edge = edgeNext[edge]) {
            int next = edgeTo[edge];
            if (removed[next]) continue;
            int part;
            if (parent[next] == centroid) {
                part = subtreeSize[next];
            } else if (parent[centroid] == next) {
                part = total - subtreeSize[centroid];
            } else {
                continue;
            }
            if (part > total / 2) {
                heavy = next;
                break;
            }
        }
        if (heavy == -1) return centroid;
        centroid = heavy;
    }
}

void processCentroid(int centroid) {
    int base = crowded[centroid] ? 1 : 0;
    int pathCount = 0;
    int component = 0;
    for (int edge = head[centroid]; edge != -1; edge = edgeNext[edge]) {
        int start = edgeTo[edge];
        if (removed[start]) continue;
        int top = 0;
        stackNode[0] = start;
        stackParent[0] = centroid;
        stackCount[0] = base + (crowded[start] ? 1 : 0);
        stackSum[0] = edgeWeight[edge];
        while (top >= 0) {
            int node = stackNode[top];
            int comeFrom = stackParent[top];
            int count = stackCount[top];
            int sum = stackSum[top];
            top--;
            pathList[pathCount].count = count;
            pathList[pathCount].sum = sum;
            pathList[pathCount].component = component;
            pathCount++;
            for (int nextEdge = head[node]; nextEdge != -1; nextEdge = edgeNext[nextEdge]) {
                int next = edgeTo[nextEdge];
                if (next == comeFrom || removed[next]) continue;
                top++;
                stackNode[top] = next;
                stackParent[top] = node;
                stackCount[top] = count + (crowded[next] ? 1 : 0);
                stackSum[top] = sum + edgeWeight[nextEdge];
            }
        }
        component++;
    }
    int maxCount = 0;
    for (int index = 0; index < pathCount; index++) {
        int count = pathList[index].count;
        countBucket[count]++;
        if (count > maxCount) maxCount = count;
    }
    int position = 0;
    for (int count = 0; count <= maxCount; count++) {
        int amount = countBucket[count];
        countBucket[count] = position;
        position += amount;
    }
    for (int index = 0; index < pathCount; index++) {
        int count = pathList[index].count;
        sortedPaths[countBucket[count]++] = pathList[index];
    }
    for (int count = 0; count <= maxCount; count++) countBucket[count] = 0;
    int bestSum = NEG;
    int bestComponent = -1;
    int secondSum = NEG;
    int secondComponent = -1;
    for (int index = 0; index < pathCount; index++) {
        int sum = sortedPaths[index].sum;
        int componentId = sortedPaths[index].component;
        if (componentId == bestComponent) {
            if (sum > bestSum) bestSum = sum;
        } else if (sum > bestSum) {
            secondSum = bestSum;
            secondComponent = bestComponent;
            bestSum = sum;
            bestComponent = componentId;
        } else if (componentId == secondComponent) {
            if (sum > secondSum) secondSum = sum;
        } else if (sum > secondSum) {
            secondSum = sum;
            secondComponent = componentId;
        }
        prefixBestSum[index] = bestSum;
        prefixBestComponent[index] = bestComponent;
        prefixSecondSum[index] = secondSum;
        prefixSecondComponent[index] = secondComponent;
    }
    for (int index = 0; index < pathCount; index++) {
        if (sortedPaths[index].count <= crowdedLimit && sortedPaths[index].sum > answer) {
            answer = sortedPaths[index].sum;
        }
    }
    int right = pathCount - 1;
    for (int index = 0; index < pathCount; index++) {
        while (right >= 0 &&
               sortedPaths[index].count + sortedPaths[right].count - base > crowdedLimit) {
            right--;
        }
        if (right < 0) break;
        int partner;
        if (prefixBestComponent[right] != sortedPaths[index].component) {
            partner = prefixBestSum[right];
        } else {
            partner = prefixSecondSum[right];
        }
        if (partner != NEG) {
            int total = partner + sortedPaths[index].sum;
            if (total > answer) answer = total;
        }
    }
}

void decompose() {
    int stackSize = 0;
    componentStack[stackSize++] = 1;
    while (stackSize > 0) {
        int start = componentStack[--stackSize];
        int centroid = findCentroid(start);
        processCentroid(centroid);
        removed[centroid] = true;
        for (int edge = head[centroid]; edge != -1; edge = edgeNext[edge]) {
            int next = edgeTo[edge];
            if (!removed[next]) componentStack[stackSize++] = next;
        }
    }
}

bool readInt(int &value) {
    return std::scanf("%d", &value) == 1;
}

}

int main() {
    for (int node = 0; node < MAXN; node++) head[node] = -1;
    if (!readInt(nodeCount)) return 0;
    if (!readInt(crowdedLimit)) return 0;
    if (!readInt(crowdedCount)) return 0;
    for (int index = 0; index < crowdedCount; index++) {
        int node;
        if (!readInt(node)) return 0;
        if (node >= 1 && node <= nodeCount) crowded[node] = true;
    }
    for (int index = 0; index < nodeCount - 1; index++) {
        int from;
        int to;
        int weight;
        if (!readInt(from)) return 0;
        if (!readInt(to)) return 0;
        if (!readInt(weight)) return 0;
        addEdge(from, to, weight);
        addEdge(to, from, weight);
    }
    decompose();
    std::printf("%d\n", answer);
    return 0;
}
