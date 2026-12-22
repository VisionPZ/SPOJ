#include <cstdio>

const int MAX_SIDE = 705;
const int MAX_CELLS = MAX_SIDE * MAX_SIDE;
const int INF = 1000000000;

static char inputBuf[1 << 16];
static int inputPos = 0;
static int inputLen = 0;

static char grid[MAX_CELLS];
static int distBuf[MAX_CELLS];
static int dangerTime[MAX_CELLS];
static int queueBuf[MAX_CELLS];

static int nextByte() {
    if (inputPos >= inputLen) {
        inputLen = (int)fread(inputBuf, 1, sizeof(inputBuf), stdin);
        inputPos = 0;
        if (inputLen == 0) {
            return -1;
        }
    }
    return (unsigned char)inputBuf[inputPos++];
}

static int readInt() {
    int ch = nextByte();
    while (ch != -1 && ch <= ' ') {
        ch = nextByte();
    }
    int value = 0;
    while (ch >= '0' && ch <= '9') {
        value = value * 10 + (ch - '0');
        ch = nextByte();
    }
    return value;
}

static int readMapChar() {
    int ch = nextByte();
    while (ch != -1 && ch <= ' ') {
        ch = nextByte();
    }
    return ch;
}

static void runVikingBfs(int startCell, int stride) {
    int deltas[4];
    deltas[0] = -stride;
    deltas[1] = stride;
    deltas[2] = -1;
    deltas[3] = 1;

    int head = 0;
    int tail = 0;
    distBuf[startCell] = 0;
    queueBuf[tail++] = startCell;

    while (head < tail) {
        int curr = queueBuf[head++];
        int nextDist = distBuf[curr] + 1;
        for (int d = 0; d < 4; ++d) {
            int nxt = curr + deltas[d];
            if (grid[nxt] != 'I' && distBuf[nxt] == INF) {
                distBuf[nxt] = nextDist;
                queueBuf[tail++] = nxt;
            }
        }
    }
}

static void computeDangerTimes(int rows, int cols, int stride) {
    for (int r = 1; r <= rows; ++r) {
        int rowBase = r * stride;
        int c = 1;
        while (c <= cols) {
            if (grid[rowBase + c] == 'I') {
                ++c;
                continue;
            }
            int segStart = c;
            int minDist = INF;
            while (c <= cols && grid[rowBase + c] != 'I') {
                int d = distBuf[rowBase + c];
                if (d < minDist) {
                    minDist = d;
                }
                ++c;
            }
            for (int k = segStart; k < c; ++k) {
                if (minDist < dangerTime[rowBase + k]) {
                    dangerTime[rowBase + k] = minDist;
                }
            }
        }
    }

    for (int c = 1; c <= cols; ++c) {
        int r = 1;
        while (r <= rows) {
            if (grid[r * stride + c] == 'I') {
                ++r;
                continue;
            }
            int segStart = r;
            int minDist = INF;
            while (r <= rows && grid[r * stride + c] != 'I') {
                int d = distBuf[r * stride + c];
                if (d < minDist) {
                    minDist = d;
                }
                ++r;
            }
            for (int k = segStart; k < r; ++k) {
                int idx = k * stride + c;
                if (minDist < dangerTime[idx]) {
                    dangerTime[idx] = minDist;
                }
            }
        }
    }
}

static int canReachTreasure(int startCell, int treasureCell, int totalCells, int stride) {
    for (int i = 0; i < totalCells; ++i) {
        distBuf[i] = -1;
    }

    int deltas[4];
    deltas[0] = -stride;
    deltas[1] = stride;
    deltas[2] = -1;
    deltas[3] = 1;

    int head = 0;
    int tail = 0;
    distBuf[startCell] = 0;
    queueBuf[tail++] = startCell;

    while (head < tail) {
        int curr = queueBuf[head++];
        int nextDist = distBuf[curr] + 1;
        for (int d = 0; d < 4; ++d) {
            int nxt = curr + deltas[d];
            if (grid[nxt] != 'I' && distBuf[nxt] == -1 && nextDist < dangerTime[nxt]) {
                if (nxt == treasureCell) {
                    return 1;
                }
                distBuf[nxt] = nextDist;
                queueBuf[tail++] = nxt;
            }
        }
    }
    return 0;
}

int main() {
    int rows = readInt();
    int cols = readInt();
    if (rows <= 0 || cols <= 0) {
        return 0;
    }

    int stride = cols + 2;
    int totalCells = (rows + 2) * stride;
    for (int i = 0; i < totalCells; ++i) {
        grid[i] = 'I';
        distBuf[i] = INF;
        dangerTime[i] = INF;
    }

    int vikingCell = -1;
    int playerCell = -1;
    int treasureCell = -1;

    for (int r = 1; r <= rows; ++r) {
        int rowBase = r * stride;
        for (int c = 1; c <= cols; ++c) {
            int ch = readMapChar();
            int idx = rowBase + c;
            grid[idx] = (char)ch;
            if (ch == 'V') {
                vikingCell = idx;
            } else if (ch == 'Y') {
                playerCell = idx;
            } else if (ch == 'T') {
                treasureCell = idx;
            }
        }
    }

    runVikingBfs(vikingCell, stride);
    computeDangerTimes(rows, cols, stride);
    int safe = canReachTreasure(playerCell, treasureCell, totalCells, stride);
    puts(safe ? "YES" : "NO");
    return 0;
}
