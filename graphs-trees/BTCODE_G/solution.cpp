#include <cstdio>
#include <cstddef>

static const int MAXN = 100005;
static const int MAXE = 2 * MAXN;

static int adjacencyHead[MAXN];
static int adjacencyNext[MAXE];
static int adjacencyTo[MAXE];
static int edgeCount;
static int dsuParent[MAXN];
static int dsuSize[MAXN];
static int nodeColor[MAXN];

static char inputData[1 << 23];
static std::size_t inputLength;
static std::size_t inputPosition;

static bool readInt(int &value) {
    while (inputPosition < inputLength) {
        char current = inputData[inputPosition];
        if ((current >= '0' && current <= '9') || current == '-') break;
        ++inputPosition;
    }
    if (inputPosition >= inputLength) return false;
    int sign = 1;
    if (inputData[inputPosition] == '-') {
        sign = -1;
        ++inputPosition;
    }
    int parsed = 0;
    bool hasDigit = false;
    while (inputPosition < inputLength) {
        char current = inputData[inputPosition];
        if (current < '0' || current > '9') break;
        parsed = parsed * 10 + (current - '0');
        hasDigit = true;
        ++inputPosition;
    }
    value = sign * parsed;
    return hasDigit;
}

static char outputData[1 << 20];
static std::size_t outputLength;

static void writeAnswer(bool monochromatic) {
    if (monochromatic) {
        outputData[outputLength++] = 'Y';
        outputData[outputLength++] = 'E';
        outputData[outputLength++] = 'S';
    } else {
        outputData[outputLength++] = 'N';
        outputData[outputLength++] = 'O';
    }
    outputData[outputLength++] = '\n';
}

static int findRoot(int node) {
    while (dsuParent[node] != node) {
        dsuParent[node] = dsuParent[dsuParent[node]];
        node = dsuParent[node];
    }
    return node;
}

static void unionSets(int first, int second) {
    int rootFirst = findRoot(first);
    int rootSecond = findRoot(second);
    if (rootFirst == rootSecond) return;
    if (dsuSize[rootFirst] < dsuSize[rootSecond]) {
        int temporary = rootFirst;
        rootFirst = rootSecond;
        rootSecond = temporary;
    }
    dsuParent[rootSecond] = rootFirst;
    dsuSize[rootFirst] += dsuSize[rootSecond];
}

int main() {
    while (inputLength < sizeof(inputData)) {
        std::size_t got = fread(inputData + inputLength, 1,
                                sizeof(inputData) - inputLength, stdin);
        if (got == 0) break;
        inputLength += got;
    }
    int n;
    if (!readInt(n)) return 0;
    for (int i = 0; i < n; ++i) {
        adjacencyHead[i] = -1;
        dsuParent[i] = i;
        dsuSize[i] = 1;
        nodeColor[i] = 0;
    }
    edgeCount = 0;
    for (int i = 0; i + 1 < n; ++i) {
        int u;
        int v;
        if (!readInt(u) || !readInt(v)) return 1;
        adjacencyTo[edgeCount] = v;
        adjacencyNext[edgeCount] = adjacencyHead[u];
        adjacencyHead[u] = edgeCount++;
        adjacencyTo[edgeCount] = u;
        adjacencyNext[edgeCount] = adjacencyHead[v];
        adjacencyHead[v] = edgeCount++;
    }
    int q;
    if (!readInt(q)) return 1;
    for (int i = 0; i < q; ++i) {
        int kind;
        int a;
        int b;
        if (!readInt(kind) || !readInt(a) || !readInt(b)) return 1;
        if (kind == 1) {
            nodeColor[a] = b;
            for (int e = adjacencyHead[a]; e != -1; e = adjacencyNext[e]) {
                int neighbor = adjacencyTo[e];
                if (nodeColor[neighbor] == b) {
                    unionSets(a, neighbor);
                }
            }
        } else {
            bool monochromatic = false;
            if (a == b) {
                monochromatic = nodeColor[a] != 0;
            } else if (nodeColor[a] != 0 && findRoot(a) == findRoot(b)) {
                monochromatic = true;
            }
            writeAnswer(monochromatic);
        }
    }
    if (outputLength > 0) {
        if (fwrite(outputData, 1, outputLength, stdout) != outputLength) return 1;
    }
    return 0;
}
