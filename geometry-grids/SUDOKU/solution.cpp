#include <cstdio>
#include <cstring>

const int maximumNodes = 16 * 16 * 16 * 4 + 32768;
const int columnTotal = 16 * 16 * 4;

int nodeLeft[maximumNodes], nodeRight[maximumNodes];
int nodeUp[maximumNodes], nodeDown[maximumNodes];
int nodeColumn[maximumNodes], nodeRow[maximumNodes];
int columnCount[columnTotal + 1];
int nodePool;
int solutionRows[300], solutionSize;

char puzzle[16][17];

void buildColumnHeaders() {
    for (int i = 0; i <= columnTotal; ++i) {
        nodeLeft[i] = i - 1;
        nodeRight[i] = i + 1;
        nodeUp[i] = i;
        nodeDown[i] = i;
        columnCount[i] = 0;
    }
    nodeLeft[0] = columnTotal;
    nodeRight[columnTotal] = 0;
    nodePool = columnTotal + 1;
}

void addDancingRow(int rowCode, int a, int b, int c, int d) {
    int cols[4] = {a, b, c, d};
    int nodes[4];
    for (int i = 0; i < 4; ++i) {
        int n = nodePool++;
        nodes[i] = n;
        nodeColumn[n] = cols[i];
        nodeRow[n] = rowCode;
        nodeUp[n] = nodeUp[cols[i]];
        nodeDown[n] = cols[i];
        nodeDown[nodeUp[cols[i]]] = n;
        nodeUp[cols[i]] = n;
        ++columnCount[cols[i]];
    }
    for (int i = 0; i < 4; ++i) {
        int prev = nodes[(i + 3) % 4];
        int next = nodes[(i + 1) % 4];
        nodeLeft[nodes[i]] = prev;
        nodeRight[nodes[i]] = next;
    }
}

void coverColumn(int colIndex) {
    nodeRight[nodeLeft[colIndex]] = nodeRight[colIndex];
    nodeLeft[nodeRight[colIndex]] = nodeLeft[colIndex];
    for (int i = nodeDown[colIndex]; i != colIndex; i = nodeDown[i]) {
        for (int j = nodeRight[i]; j != i; j = nodeRight[j]) {
            nodeDown[nodeUp[j]] = nodeDown[j];
            nodeUp[nodeDown[j]] = nodeUp[j];
            --columnCount[nodeColumn[j]];
        }
    }
}

void uncoverColumn(int colIndex) {
    for (int i = nodeUp[colIndex]; i != colIndex; i = nodeUp[i]) {
        for (int j = nodeLeft[i]; j != i; j = nodeLeft[j]) {
            nodeDown[nodeUp[j]] = j;
            nodeUp[nodeDown[j]] = j;
            ++columnCount[nodeColumn[j]];
        }
    }
    nodeRight[nodeLeft[colIndex]] = colIndex;
    nodeLeft[nodeRight[colIndex]] = colIndex;
}

int searchDlx(int depth) {
    if (nodeRight[0] == 0) {
        solutionSize = depth;
        return 1;
    }
    int bestCount = 1000000, bestCol = -1;
    for (int i = nodeRight[0]; i != 0; i = nodeRight[i]) {
        if (columnCount[i] < bestCount) {
            bestCount = columnCount[i];
            bestCol = i;
            if (bestCount == 1) break;
        }
    }
    if (bestCol == -1) return 0;
    coverColumn(bestCol);
    for (int i = nodeDown[bestCol]; i != bestCol; i = nodeDown[i]) {
        solutionRows[depth] = nodeRow[i];
        for (int j = nodeRight[i]; j != i; j = nodeRight[j]) {
            coverColumn(nodeColumn[j]);
        }
        if (searchDlx(depth + 1)) return 1;
        for (int j = nodeLeft[i]; j != i; j = nodeLeft[j]) {
            uncoverColumn(nodeColumn[j]);
        }
    }
    uncoverColumn(bestCol);
    return 0;
}

void solvePuzzle() {
    buildColumnHeaders();
    for (int r = 0; r < 16; ++r) {
        for (int c = 0; c < 16; ++c) {
            int boxCode = (r / 4) * 4 + (c / 4);
            int cellCol = r * 16 + c + 1;
            if (puzzle[r][c] != '-') {
                int v = puzzle[r][c] - 'A';
                int rowCode = r * 256 + c * 16 + v;
                int rowValCol = 256 + r * 16 + v + 1;
                int colValCol = 512 + c * 16 + v + 1;
                int boxValCol = 768 + boxCode * 16 + v + 1;
                addDancingRow(rowCode, cellCol, rowValCol, colValCol, boxValCol);
            } else {
                for (int v = 0; v < 16; ++v) {
                    int rowCode = r * 256 + c * 16 + v;
                    int rowValCol = 256 + r * 16 + v + 1;
                    int colValCol = 512 + c * 16 + v + 1;
                    int boxValCol = 768 + boxCode * 16 + v + 1;
                    addDancingRow(rowCode, cellCol, rowValCol, colValCol, boxValCol);
                }
            }
        }
    }
    if (searchDlx(0)) {
        for (int i = 0; i < solutionSize; ++i) {
            int code = solutionRows[i];
            int r = code / 256;
            int c = (code / 16) % 16;
            int v = code % 16;
            puzzle[r][c] = 'A' + v;
        }
    }
}

int main() {
    int datasetCount;
    scanf("%d", &datasetCount);
    while (datasetCount--) {
        for (int i = 0; i < 16; ++i) {
            scanf("%s", puzzle[i]);
        }
        solvePuzzle();
        for (int i = 0; i < 16; ++i) {
            puts(puzzle[i]);
        }
    }
    return 0;
}