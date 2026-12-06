#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>
using namespace std;

static char *inputBuffer;
static size_t inputPos, inputLen;

static void readAll() {
    size_t capacity = 1u << 22;
    if (fseek(stdin, 0, SEEK_END) == 0) {
        long fileSize = ftell(stdin);
        if (fileSize > 0) capacity = (size_t)fileSize + 1;
        fseek(stdin, 0, SEEK_SET);
    }
    inputBuffer = (char*)malloc(capacity);
    inputLen = 0;
    while (true) {
        if (inputLen + (1u << 16) > capacity) {
            capacity <<= 1;
            inputBuffer = (char*)realloc(inputBuffer, capacity);
        }
        size_t bytesRead = fread(inputBuffer + inputLen, 1, 1u << 16, stdin);
        if (bytesRead == 0) break;
        inputLen += bytesRead;
    }
    inputPos = 0;
}

static inline void skipSpace() {
    while (inputPos < inputLen && (unsigned char)inputBuffer[inputPos] <= ' ') inputPos++;
}

static inline int nextInt() {
    skipSpace();
    int value = 0;
    while (inputPos < inputLen && inputBuffer[inputPos] >= '0' && inputBuffer[inputPos] <= '9') {
        value = value * 10 + (inputBuffer[inputPos] - '0');
        inputPos++;
    }
    return value;
}

static inline long long nextLong() {
    skipSpace();
    long long value = 0;
    while (inputPos < inputLen && inputBuffer[inputPos] >= '0' && inputBuffer[inputPos] <= '9') {
        value = value * 10 + (inputBuffer[inputPos] - '0');
        inputPos++;
    }
    return value;
}

static inline char nextChar() {
    skipSpace();
    if (inputPos < inputLen) return inputBuffer[inputPos++];
    return 0;
}

void solveTestCase(int N, long long index) {
    vector<string> matrix(N);
    for (int i = 0; i < N; i++) {
        matrix[i].resize(N);
        for (int j = 0; j < N; j++) {
            matrix[i][j] = nextChar();
        }
    }

    vector<vector<long long> > cntUpper(N + 1, vector<long long>(N + 1, 0));
    vector<vector<long long> > cntLower(N + 1, vector<long long>(N + 1, 0));
    cntUpper[N - 1][N - 1] = cntLower[N - 1][N - 1] = 1;

    for (int i = N - 1; i >= 0; i--) {
        for (int j = N - 1; j >= 0; j--) {
            if (i == N - 1 && j == N - 1) continue;
            if (i <= j) {
                cntUpper[i][j] = cntUpper[i][j + 1];
                if (i < j) cntUpper[i][j] += cntUpper[i + 1][j];
            }
            if (i >= j) {
                cntLower[i][j] = cntLower[i + 1][j];
                if (i > j) cntLower[i][j] += cntLower[i][j + 1];
            }
        }
    }

    long long totalPaths = cntUpper[0][0] + cntLower[0][0];
    index %= totalPaths;

    string result;
    result.push_back(matrix[0][0]);

    vector<vector<long long> > reachUpper(N, vector<long long>(N, 0));
    vector<vector<long long> > reachLower(N, vector<long long>(N, 0));
    reachUpper[0][0] = reachLower[0][0] = 1;

    for (int step = 1; step <= 2 * N - 3; step++) {
        long long charCount[26] = {};

        for (int row = 0; row < N; row++) {
            int col = step - row;
            if (col < 0 || col >= N) continue;
            int charIndex = matrix[row][col] - 'A';

            if (row <= col) {
                long long waysHere = 0;
                if (row > 0) waysHere += reachUpper[row - 1][col];
                if (col > row) waysHere += reachUpper[row][col - 1];
                charCount[charIndex] += waysHere * cntUpper[row][col];
            }

            if (row >= col) {
                long long waysHere = 0;
                if (col > 0) waysHere += reachLower[row][col - 1];
                if (row > col) waysHere += reachLower[row - 1][col];
                charCount[charIndex] += waysHere * cntLower[row][col];
            }
        }

        char chosenChar = 0;
        for (int ch = 0; ch < 26; ch++) {
            if (index >= charCount[ch]) {
                index -= charCount[ch];
            } else {
                chosenChar = (char)('A' + ch);
                break;
            }
        }
        result.push_back(chosenChar);

        for (int row = 0; row < N; row++) {
            int col = step - row;
            if (col < 0 || col >= N) continue;
            if (matrix[row][col] != chosenChar) continue;

            if (row <= col) {
                if (row > 0) reachUpper[row][col] += reachUpper[row - 1][col];
                if (col > row) reachUpper[row][col] += reachUpper[row][col - 1];
            }

            if (row >= col) {
                if (col > 0) reachLower[row][col] += reachLower[row][col - 1];
                if (row > col) reachLower[row][col] += reachLower[row - 1][col];
            }
        }
    }

    if (N > 1) result.push_back(matrix[N - 1][N - 1]);
    printf("%s\n", result.c_str());
}

int main() {
    readAll();
    int testCaseCount = nextInt();
    string outputBuffer;
    outputBuffer.reserve(1u << 20);

    for (int tc = 0; tc < testCaseCount; tc++) {
        int N = nextInt();
        long long index = nextLong();
        solveTestCase(N, index);
    }

    free(inputBuffer);
    return 0;
}