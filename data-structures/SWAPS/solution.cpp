#include <cstdio>

using int64 = long long;

static const int MAXV = 50000;
static const int MAXN = 250000;
static const int BS = 512;

static char inputBuffer[1 << 23];
static int inputPos, inputLen;

static int nextInt() {
    while (inputPos < inputLen && (inputBuffer[inputPos] < '0' || inputBuffer[inputPos] > '9'))
        inputPos += 1;
    int value = 0;
    while (inputPos < inputLen && inputBuffer[inputPos] >= '0' && inputBuffer[inputPos] <= '9') {
        value = value * 10 + (inputBuffer[inputPos] - '0');
        inputPos += 1;
    }
    return value;
}

static char outputBuffer[1 << 18];
static int outputPos;

static void flushOutput() {
    if (outputPos) {
        fwrite(outputBuffer, 1, outputPos, stdout);
        outputPos = 0;
    }
}

static void writeInt(int64 value) {
    char temp[20];
    int tempPos = 0;
    if (value == 0) {
        temp[tempPos++] = '0';
    } else {
        while (value) {
            temp[tempPos++] = char('0' + (value % 10));
            value /= 10;
        }
    }
    for (int i = tempPos - 1; i >= 0; i -= 1) {
        outputBuffer[outputPos++] = temp[i];
        if (outputPos >= (1 << 18) - 20) flushOutput();
    }
    outputBuffer[outputPos++] = '\n';
    if (outputPos >= (1 << 18) - 20) flushOutput();
}

static int blockBit[MAXN / BS + 2][MAXV + 2];
static int blockSize[MAXN / BS + 2];
static int A[MAXN];
static int N, M;
static int blockCount;
static int64 currentInversions;

static void bitAdd(int blockIdx, int idx, int val) {
    int *bit = blockBit[blockIdx];
    if (idx < 1) idx = 1;
    if (idx > MAXV) idx = MAXV;
    while (idx <= MAXV) {
        bit[idx] += val;
        idx += idx & -idx;
    }
}

static int bitSum(const int *bit, int idx) {
    int res = 0;
    if (idx < 1) return 0;
    if (idx > MAXV) idx = MAXV;
    while (idx > 0) {
        res += bit[idx];
        idx -= idx & -idx;
    }
    return res;
}

int main() {
    inputLen = fread(inputBuffer, 1, sizeof(inputBuffer), stdin);
    inputPos = 0;

    N = nextInt();
    for (int i = 0; i < N; i += 1) {
        int v = nextInt();
        if (v < 1) v = 1;
        if (v > MAXV) v = MAXV;
        A[i] = v;
    }
    M = nextInt();

    blockCount = (N + BS - 1) / BS;
    for (int i = 0; i < blockCount; i += 1) {
        int start = i * BS;
        int end = start + BS;
        if (end > N) end = N;
        blockSize[i] = end - start;
        for (int j = start; j < end; j += 1)
            bitAdd(i, A[j], 1);
    }

    {
        static int tempBit[MAXV + 2];
        currentInversions = 0;
        for (int i = N - 1; i >= 0; i -= 1) {
            int value = A[i];
            if (value > 1)
                currentInversions += bitSum(tempBit, value - 1);
            if (value >= 1 && value <= MAXV) {
                int idx = value;
                while (idx <= MAXV) {
                    tempBit[idx] += 1;
                    idx += idx & -idx;
                }
            }
        }
    }

    for (int q = 0; q < M; q += 1) {
        int pos = nextInt() - 1;
        int newVal = nextInt();
        if (newVal < 1) newVal = 1;
        if (newVal > MAXV) newVal = MAXV;
        int oldVal = A[pos];
        if (oldVal == newVal) {
            writeInt(currentInversions);
            continue;
        }

        int blockIdx = pos / BS;
        int blockStart = blockIdx * BS;
        int blockEnd = blockStart + blockSize[blockIdx];
        int64 delta = 0;

        for (int j = pos + 1; j < blockEnd; j += 1) {
            if (A[j] < oldVal) delta -= 1;
            if (A[j] < newVal) delta += 1;
        }

        for (int j = blockStart; j < pos; j += 1) {
            if (A[j] > oldVal) delta -= 1;
            if (A[j] > newVal) delta += 1;
        }

        for (int b = blockIdx + 1; b < blockCount; b += 1) {
            int cntOld = bitSum(blockBit[b], oldVal - 1);
            int cntNew = bitSum(blockBit[b], newVal - 1);
            delta += cntNew - cntOld;
        }

        for (int b = 0; b < blockIdx; b += 1) {
            int total = blockSize[b];
            int cntOld = total - bitSum(blockBit[b], oldVal);
            int cntNew = total - bitSum(blockBit[b], newVal);
            delta += cntNew - cntOld;
        }

        bitAdd(blockIdx, oldVal, -1);
        bitAdd(blockIdx, newVal, 1);
        A[pos] = newVal;
        currentInversions += delta;
        writeInt(currentInversions);
    }

    flushOutput();
    return 0;
}