#include <cstdio>
#include <string>
#include <vector>

struct Graph {
    std::vector<int> head;
    std::vector<int> to;
    std::vector<int> next;
    int edgeCount = 0;

    void init(int vertexCount, int edgeCountWanted) {
        head.assign(vertexCount + 1, -1);
        to.resize(edgeCountWanted);
        next.resize(edgeCountWanted);
        edgeCount = 0;
    }

    void addEdge(int fromVertex, int toVertex) {
        to[edgeCount] = toVertex;
        next[edgeCount] = head[fromVertex];
        head[fromVertex] = edgeCount;
        ++edgeCount;
    }
};

static Graph reverseGraph;
static Graph forwardGraph;
static std::vector<int> dfsNumber;
static std::vector<int> dfsOrder;
static std::vector<int> parent;
static std::vector<int> semi;
static std::vector<int> ancestor;
static std::vector<int> label;
static std::vector<int> idom;
static std::vector<int> bucketHead;
static std::vector<int> bucketNext;
static std::vector<int> pathNodes;
static std::vector<int> dfsVertexStack;
static std::vector<int> dfsEdgeStack;
static int dfsCounter = 0;

static void dfs(int rootVertex) {
    int stackTop = 0;
    dfsCounter = 1;
    dfsNumber[rootVertex] = 1;
    dfsOrder[1] = rootVertex;
    semi[rootVertex] = 1;
    dfsVertexStack[0] = rootVertex;
    dfsEdgeStack[0] = reverseGraph.head[rootVertex];
    while (stackTop >= 0) {
        int edgeIdx = dfsEdgeStack[stackTop];
        if (edgeIdx != -1) {
            dfsEdgeStack[stackTop] = reverseGraph.next[edgeIdx];
            int nextVertex = reverseGraph.to[edgeIdx];
            if (dfsNumber[nextVertex] == 0) {
                parent[nextVertex] = dfsVertexStack[stackTop];
                ++dfsCounter;
                dfsNumber[nextVertex] = dfsCounter;
                dfsOrder[dfsCounter] = nextVertex;
                semi[nextVertex] = dfsCounter;
                ++stackTop;
                dfsVertexStack[stackTop] = nextVertex;
                dfsEdgeStack[stackTop] = reverseGraph.head[nextVertex];
            }
        } else {
            --stackTop;
        }
    }
}

static void compress(int vertex) {
    int pathTop = 0;
    int current = vertex;
    while (ancestor[ancestor[current]] != 0) {
        pathNodes[pathTop] = current;
        ++pathTop;
        current = ancestor[current];
    }
    while (pathTop > 0) {
        --pathTop;
        int node = pathNodes[pathTop];
        int parentNode = ancestor[node];
        if (semi[label[parentNode]] < semi[label[node]]) {
            label[node] = label[parentNode];
        }
        ancestor[node] = ancestor[parentNode];
    }
}

static int eval(int vertex) {
    if (ancestor[vertex] == 0) {
        return label[vertex];
    }
    compress(vertex);
    return label[vertex];
}

static void link(int vertex, int child) {
    ancestor[child] = vertex;
}

static void computeDominators(int vertexCount, int rootVertex) {
    for (int vertex = 0; vertex <= vertexCount; ++vertex) {
        dfsNumber[vertex] = 0;
        semi[vertex] = 0;
        ancestor[vertex] = 0;
        label[vertex] = vertex;
        idom[vertex] = 0;
        bucketHead[vertex] = -1;
        parent[vertex] = 0;
    }
    dfsCounter = 0;
    dfs(rootVertex);
    int idx = dfsCounter;
    while (idx >= 2) {
        int currentVertex = dfsOrder[idx];
        int edgeIdx = forwardGraph.head[currentVertex];
        while (edgeIdx != -1) {
            int prevVertex = forwardGraph.to[edgeIdx];
            if (dfsNumber[prevVertex] != 0) {
                int candidate = eval(prevVertex);
                if (semi[candidate] < semi[currentVertex]) {
                    semi[currentVertex] = semi[candidate];
                }
            }
            edgeIdx = forwardGraph.next[edgeIdx];
        }
        int semiVertex = dfsOrder[semi[currentVertex]];
        bucketNext[currentVertex] = bucketHead[semiVertex];
        bucketHead[semiVertex] = currentVertex;
        int bucketIdx = bucketHead[currentVertex];
        while (bucketIdx != -1) {
            int childVertex = bucketIdx;
            int candidate = eval(childVertex);
            if (semi[childVertex] == semi[candidate]) {
                idom[childVertex] = currentVertex;
            } else {
                idom[childVertex] = candidate;
            }
            bucketIdx = bucketNext[childVertex];
        }
        bucketHead[currentVertex] = -1;
        if (parent[currentVertex] != 0) {
            link(parent[currentVertex], currentVertex);
        }
        --idx;
    }
    for (int orderIndex = 2; orderIndex <= dfsCounter; ++orderIndex) {
        int currentVertex = dfsOrder[orderIndex];
        if (idom[currentVertex] != 0 && idom[currentVertex] != dfsOrder[semi[currentVertex]]) {
            idom[currentVertex] = idom[idom[currentVertex]];
        }
    }
    idom[rootVertex] = 0;
}

int main() {
    std::string inputData;
    char readChunk[1 << 16];
    size_t chunkLength;
    while ((chunkLength = fread(readChunk, 1, sizeof readChunk, stdin)) > 0) {
        inputData.append(readChunk, chunkLength);
    }
    size_t scanPos = 0;
    auto nextInt = [&inputData, &scanPos]() {
        while (scanPos < inputData.size() && (inputData[scanPos] < '0' || inputData[scanPos] > '9')) {
            ++scanPos;
        }
        int value = 0;
        while (scanPos < inputData.size() && inputData[scanPos] >= '0' && inputData[scanPos] <= '9') {
            value = value * 10 + (inputData[scanPos] - '0');
            ++scanPos;
        }
        return value;
    };
    std::string outputBuffer;
    int caseCount = nextInt();
    for (int caseIndex = 0; caseIndex < caseCount; ++caseIndex) {
        int planetCount = nextInt();
        int connectionCount = nextInt();
        reverseGraph.init(planetCount, connectionCount);
        forwardGraph.init(planetCount, connectionCount);
        for (int edgeIndex = 0; edgeIndex < connectionCount; ++edgeIndex) {
            int fromPlanet = nextInt();
            int toPlanet = nextInt();
            reverseGraph.addEdge(toPlanet, fromPlanet);
            forwardGraph.addEdge(fromPlanet, toPlanet);
        }
        dfsNumber.assign(planetCount + 1, 0);
        dfsOrder.assign(planetCount + 1, 0);
        parent.assign(planetCount + 1, 0);
        semi.assign(planetCount + 1, 0);
        ancestor.assign(planetCount + 1, 0);
        label.assign(planetCount + 1, 0);
        idom.assign(planetCount + 1, 0);
        bucketHead.assign(planetCount + 1, -1);
        bucketNext.assign(planetCount + 1, 0);
        pathNodes.assign(planetCount + 1, 0);
        dfsVertexStack.assign(planetCount + 1, 0);
        dfsEdgeStack.assign(planetCount + 1, 0);
        computeDominators(planetCount, planetCount);
        int resultVertex = idom[1];
        if (resultVertex == 0) {
            resultVertex = planetCount;
        }
        outputBuffer += std::to_string(resultVertex);
        outputBuffer += '\n';
    }
    fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
    return 0;
}
