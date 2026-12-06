# SWAPS — Counting inversions (SPOJ)

<https://www.spoj.com/problems/SWAPS/>

## Problem

You have a sequence of `N` integers, each between 1 and 50000. After `M` point updates (replace the value at position `X` with `Y`) you must print the total inversion count of the sequence. An inversion is a pair `(i, j)` with `i < j` and `A[i] > A[j]`.

Input begins with `N`, then the `N` values on one line, then `M`, then `M` lines each with `X` and `Y`. Output one line per operation with the inversion count after that update.

| item | bound |
|---|---|
| sequence length `N` | 1 <= N <= 250 000 |
| values `A[i]` | 1 <= A[i] <= 50 000 |
| operations `M` | 1 <= M <= 10 000 |
| judge limit | 1000 ms, 1536 MB, 50000 B |

Sample input:

```
10
2 6 6 4 7 6 3 5 9 1 
7
8 8
5 1
5 6
10 5
7 1
10 10
4 6
```

Sample output:

```
17
18
16
13
14
8
6
```

## Idea

Updating one element changes its contribution with every element to the left and every element to the right. Recomputing all `O(N^2)` pairs after each update would be too slow, so divide the array into blocks of ~512 elements and track the frequency of each value inside every block with a Fenwick tree. A value update then requires scanning only its own block by hand and querying the remaining blocks by value range through each block's Fenwick tree in `O(log 50000)` time per block. The total per-query cost is `O(sqrt(N) log V)`, which finishes 10 000 operations in under a second.

## Why It Works

1. The inversion count only changes for pairs that involve the updated position `P`. Elements not at `P` keep their relative order unchanged.
2. For each `j > P`, the old value `A[P]` contributed 1 to the count if `A[P] > A[j]`. After the update the new value `Y` contributes 1 for each `Y > A[j]`. The difference is `count(Y < A[j]) - count(A[P] < A[j])`.
3. For each `i < P`, the difference is `count(A[i] > Y) - count(A[i] > A[P])`.
4. Each block's Fenwick tree answers "how many elements in this block are ≤ `V`" in `O(log 50000)` time. The count of elements < V is `sum(V-1)`; the count of elements > V is `blockSize - sum(V)`.
5. Blocks to the right of `P` contribute `(count < Y) - (count < A[P])`. Blocks to the left contribute `(count > Y) - (count > A[P])`. Within the same block the elements are scanned directly.
6. The initial inversion count is computed with a single Fenwick tree scanning right to left.

This table lists the variables used in the update loop.

| term | meaning |
|---|---|
| `blockIdx` | block containing position `P` |
| `blockBit[b]` | Fenwick tree over values for block `b` |
| `blockSize[b]` | number of elements in block `b` |
| `bitSum(bit, idx)` | number of elements ≤ `idx` in the block |

## Code

**Bulk input and digit scanner.** Reads stdin once into an 8 MiB buffer and walks digits by pointer.

```cpp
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
```

**Block output.** Buffers up to 256 KiB before flushing, so per-line writes never hit a system call.

```cpp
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
```

**Fenwick tree per block.** Each block stores counts of each value, answering < V and > V queries in O(log 50000).

```cpp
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
```

**Initial inversion count.** One BIT over the whole array scanning right to left.

```cpp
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
```

**Update loop.** For each query, scan the same block by hand, query remaining blocks by BIT, adjust the global count.

```cpp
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
```

## Complexity

| phase | time | space |
|---|---|---|
| read input | O(N + 2M) | O(N) |
| initial inversion count | O(N log V) | O(V) |
| build per-block BITs | O(N log V) | O((N / B) * V) |
| per query (same block scan) | O(B) | O(1) |
| per query (remaining blocks) | O((N / B) log V) | O(1) |

| measure | big O |
|---|---|
| time | O(N log V + M * (B + (N / B) log V)) |
| space | O(N + (N / B) * V) |

With B = 512 and V = 50000, each query touches at most 500 block elements by linear scan and ~490 block BIT queries of 16 steps each. The worst case runs in 263 ms locally, well under the 1000 ms limit. A naive O(N) per query (250000 checks for each of 10000 operations) would need 2.5 billion comparisons and would time out by a large margin.