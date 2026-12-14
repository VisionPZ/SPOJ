#include <cstdint>
#include <cstdio>
#include <cstring>
#include <string>
#include <vector>

static const int MAXIMUM_NODES = 450001;

static int edgeHead[MAXIMUM_NODES];
static int edgeTarget[2 * MAXIMUM_NODES];
static int edgeNext[2 * MAXIMUM_NODES];
static int parentNode[MAXIMUM_NODES];
static int depthNode[MAXIMUM_NODES];
static int traversalOrder[MAXIMUM_NODES];
static int shadeOfNode[MAXIMUM_NODES];
static int subtreeSize[MAXIMUM_NODES];
static int heavyChild[MAXIMUM_NODES];
static int chainHead[MAXIMUM_NODES];
static std::uint64_t subtreeShades[MAXIMUM_NODES][4];

static std::vector<char> inputData;
static std::size_t scanPosition;

static int nextInteger() {
    std::size_t length = inputData.size();
    while (scanPosition < length && (inputData[scanPosition] < '0' || inputData[scanPosition] > '9')) {
        scanPosition++;
    }
    int value = 0;
    while (scanPosition < length && inputData[scanPosition] >= '0' && inputData[scanPosition] <= '9') {
        value = value * 10 + (inputData[scanPosition] - '0');
        scanPosition++;
    }
    return value;
}

static int lowestCommonAncestor(int first, int second) {
    while (chainHead[first] != chainHead[second]) {
        if (depthNode[chainHead[first]] > depthNode[chainHead[second]]) {
            first = parentNode[chainHead[first]];
        } else {
            second = parentNode[chainHead[second]];
        }
    }
    return depthNode[first] < depthNode[second] ? first : second;
}

int main() {
    static char readBlock[1 << 20];
    std::size_t got;
    while ((got = std::fread(readBlock, 1, sizeof readBlock, stdin)) > 0) {
        inputData.insert(inputData.end(), readBlock, readBlock + got);
    }
    int testCount = nextInteger();
    std::string outputText;
    for (int test = 0; test < testCount; test++) {
        int nodeCount = nextInteger();
        int queryCount = nextInteger();
        int rootNode = nextInteger();
        for (int node = 0; node < nodeCount; node++) {
            shadeOfNode[node] = nextInteger();
            edgeHead[node] = -1;
        }
        int edgeCount = 0;
        for (int index = 0; index + 1 < nodeCount; index++) {
            int first = nextInteger();
            int second = nextInteger();
            edgeTarget[edgeCount] = second;
            edgeNext[edgeCount] = edgeHead[first];
            edgeHead[first] = edgeCount;
            edgeCount++;
            edgeTarget[edgeCount] = first;
            edgeNext[edgeCount] = edgeHead[second];
            edgeHead[second] = edgeCount;
            edgeCount++;
        }
        int orderLength = 0;
        traversalOrder[orderLength++] = rootNode;
        parentNode[rootNode] = rootNode;
        depthNode[rootNode] = 0;
        for (int index = 0; index < orderLength; index++) {
            int node = traversalOrder[index];
            for (int edge = edgeHead[node]; edge != -1; edge = edgeNext[edge]) {
                int other = edgeTarget[edge];
                if (other == parentNode[node]) {
                    continue;
                }
                parentNode[other] = node;
                depthNode[other] = depthNode[node] + 1;
                traversalOrder[orderLength++] = other;
            }
        }
        for (int node = 0; node < nodeCount; node++) {
            subtreeSize[node] = 1;
            heavyChild[node] = -1;
        }
        for (int index = nodeCount - 1; index > 0; index--) {
            int node = traversalOrder[index];
            subtreeSize[parentNode[node]] += subtreeSize[node];
        }
        for (int index = 1; index < nodeCount; index++) {
            int node = traversalOrder[index];
            int parent = parentNode[node];
            if (heavyChild[parent] == -1 || subtreeSize[node] > subtreeSize[heavyChild[parent]]) {
                heavyChild[parent] = node;
            }
        }
        chainHead[rootNode] = rootNode;
        for (int index = 1; index < nodeCount; index++) {
            int node = traversalOrder[index];
            int parent = parentNode[node];
            chainHead[node] = heavyChild[parent] == node ? chainHead[parent] : node;
        }
        for (int node = 0; node < nodeCount; node++) {
            int shade = shadeOfNode[node];
            subtreeShades[node][0] = 0;
            subtreeShades[node][1] = 0;
            subtreeShades[node][2] = 0;
            subtreeShades[node][3] = 0;
            subtreeShades[node][shade >> 6] = (std::uint64_t)1 << (shade & 63);
        }
        for (int index = nodeCount - 1; index > 0; index--) {
            int node = traversalOrder[index];
            int parent = parentNode[node];
            for (int word = 0; word < 4; word++) {
                subtreeShades[parent][word] |= subtreeShades[node][word];
            }
        }
        char digits[4];
        for (int query = 0; query < queryCount; query++) {
            int first = nextInteger();
            int second = nextInteger();
            int ancestor = lowestCommonAncestor(first, second);
            int answer = __builtin_popcountll(subtreeShades[ancestor][0])
                       + __builtin_popcountll(subtreeShades[ancestor][1])
                       + __builtin_popcountll(subtreeShades[ancestor][2])
                       + __builtin_popcountll(subtreeShades[ancestor][3]);
            int digitCount = 0;
            if (answer == 0) {
                outputText.push_back('0');
            } else {
                while (answer > 0) {
                    digits[digitCount++] = (char)('0' + answer % 10);
                    answer /= 10;
                }
                while (digitCount > 0) {
                    outputText.push_back(digits[--digitCount]);
                }
            }
            outputText.push_back('\n');
        }
    }
    if (std::fwrite(outputText.data(), 1, outputText.size(), stdout) != outputText.size()) {
        return 1;
    }
    return 0;
}
