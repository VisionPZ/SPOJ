#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <map>
#include <numeric>
#include <vector>

struct Point {
    int x;
    int y;
};

struct Edge {
    int weight;
    int from;
    int to;
};

static const int maxPoints = 100005;
static const int maxEdges = 400005;

static Point points[maxPoints];
static Edge edges[maxEdges];
static int parent[maxPoints];
static int componentSize[maxPoints];

static char inputBuffer[1 << 22];
static int inputLength;
static int inputPos;

static int nextInt() {
    while (inputPos < inputLength &&
           (inputBuffer[inputPos] < '0' || inputBuffer[inputPos] > '9')) {
        inputPos++;
    }
    int value = 0;
    while (inputPos < inputLength &&
           inputBuffer[inputPos] >= '0' && inputBuffer[inputPos] <= '9') {
        value = value * 10 + (inputBuffer[inputPos] - '0');
        inputPos++;
    }
    return value;
}

static int findRoot(int node) {
    int root = node;
    while (parent[root] != root) {
        root = parent[root];
    }
    while (parent[node] != root) {
        int next = parent[node];
        parent[node] = root;
        node = next;
    }
    return root;
}

static bool joinComponents(int first, int second) {
    int firstRoot = findRoot(first);
    int secondRoot = findRoot(second);
    if (firstRoot == secondRoot) {
        return false;
    }
    if (componentSize[firstRoot] < componentSize[secondRoot]) {
        int swapRoot = firstRoot;
        firstRoot = secondRoot;
        secondRoot = swapRoot;
    }
    parent[secondRoot] = firstRoot;
    componentSize[firstRoot] += componentSize[secondRoot];
    return true;
}

int main() {
    inputLength = static_cast<int>(fread(inputBuffer, 1, sizeof(inputBuffer), stdin));
    inputPos = 0;
    int pointCount = nextInt();
    for (int index = 0; index < pointCount; index++) {
        points[index].x = nextInt();
        points[index].y = nextInt();
    }

    std::vector<int> order(pointCount);
    std::iota(order.begin(), order.end(), 0);

    int edgeCount = 0;
    for (int sweep = 0; sweep < 4; sweep++) {
        std::sort(order.begin(), order.end(), [](int first, int second) {
            return points[first].x + points[first].y <
                   points[second].x + points[second].y;
        });
        std::map<int, int> active;
        for (int index : order) {
            auto it = active.lower_bound(-points[index].y);
            while (it != active.end()) {
                int other = it->second;
                if (points[index].x - points[other].x <
                    points[index].y - points[other].y) {
                    break;
                }
                int dx = points[index].x - points[other].x;
                int dy = points[index].y - points[other].y;
                edges[edgeCount].weight = (dx < 0 ? -dx : dx) + (dy < 0 ? -dy : dy);
                edges[edgeCount].from = index;
                edges[edgeCount].to = other;
                edgeCount++;
                it = active.erase(it);
            }
            active[-points[index].y] = index;
        }
        for (int index = 0; index < pointCount; index++) {
            if (sweep & 1) {
                points[index].x = -points[index].x;
            } else {
                int oldX = points[index].x;
                points[index].x = points[index].y;
                points[index].y = oldX;
            }
        }
    }

    std::sort(edges, edges + edgeCount, [](const Edge& first, const Edge& second) {
        return first.weight < second.weight;
    });

    for (int index = 0; index < pointCount; index++) {
        parent[index] = index;
        componentSize[index] = 1;
    }

    int answer = 0;
    int accepted = 0;
    for (int index = 0; index < edgeCount && accepted < pointCount - 1; index++) {
        if (joinComponents(edges[index].from, edges[index].to)) {
            answer = edges[index].weight;
            accepted++;
        }
    }
    printf("%d\n", answer);
    return 0;
}
