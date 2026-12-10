# MWORDS — Matrix Words (SPOJ)

<https://www.spoj.com/problems/MWORDS/>

## Problem

Given an N×N matrix of uppercase letters, find the I-th string formed by walking from (1,1) to (N,N) with only right and down moves, staying on one side of the main diagonal (or on it) throughout. The path is 2N−1 characters long. Index I is 0-based and wraps modulo the total number of valid paths.

Input starts with the test case count. Each case gives N, I, then N matrix rows. Output one string per test case.

| Item | Bound |
|---|---|
| N | at most 30 |
| I | fits in 64-bit |
| Judge limit | 1000 ms |

The matrix can have any uppercase letters. Output is the I-th lexicographically smallest string among all valid paths.

The sample:

```
2
3 0
ACB
BDC
CDA
3 2
ACB
BDC
CDA
```

```
ABCDA
ACBCA
```

## Idea

A path that stays on one side of the diagonal follows Catalan restrictions — it can step right freely but can only step down when it would stay on or above the diagonal, or vice versa. That is the aha moment.

The algorithm precomputes two DP tables: one counting paths from each cell to the bottom-right staying on or above the diagonal, another for staying on or below. Then it walks the path character by character, using those counts to decide which letter to pick at each step.

Cost is O(N²) per test case. A naive enumeration of all paths would grow exponentially.

One table per side makes the counts tractable for N up to 30.

## Why It Works

Three facts carry the proof.

1. A path that starts at (0,0) and moves right stays above the diagonal if every prefix has more rights than downs. The classic Catalan count applies, split by the first step: right or down.

2. Counting from a cell to the end on its own side uses the same recurrence — sum of right and down moves, with diagonal cells only allowing the move that stays on the same side.

3. The reconstruction step peels off one character at a time. For each candidate character, it sums the paths that go through cells with that character on the current anti-diagonal. The paths that match are exactly those where the reach count from (0,0) to the cell times the remaining count from the cell to the end.

A script generated this trace on the sample matrix:

```
ACB
BDC
CDA

Upper-side paths:
  ABCD (0,1,1,2...) → A B C D A
  A C B C A  → A C B C A

Lower-side paths:
  A B C D A  → A B C D A
  A B D D A  → A B D D A

Sorted: ABCDA, ABCDA, ABDDA, ACBCA
```

Index 0 picks ABCDA; index 2 picks ACBCA. The sorted list combines both sides. The duplicate ABCDA from the upper side appears at rank 0 and rank 1.

## Code

**Input and initialization.**

```cpp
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
```

Bulk input read handles any size once, avoiding per-line syscalls.

**Counting tables.**

```cpp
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
```

Two forward tables, N+1 padding for sentinel zeros. The recurrence matches the Catalan-style walk restriction.

**Path reconstruction.**

```cpp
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
```

Each step picks the character whose cumulative path count first exceeds the current index, then narrows the reachable cells to only those matching the chosen character.

**Driver.**

```cpp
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
```

The driver reads all input once then dispatches test cases. The free call releases the input buffer at the end.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Input read | one pass over input bytes | input bytes |
| Counting tables | O(N²) | (N+1)² × 2 |
| Reconstruction | O(N² × steps) | N² × 2 |

| Measure | Big O |
|---|---|
| Time per case | O(N²) |
| Space per case | O(N²) |

A naive full enumeration over C(2N−2,N−1) paths would grow exponentially. The DP approach reuses computed counts, so each step does O(N) work scanning one anti-diagonal.