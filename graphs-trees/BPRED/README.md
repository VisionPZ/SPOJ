# BPRED — Branch Prediction (SPOJ)

<https://www.spoj.com/problems/BPRED>

## Problem

A program is a list of labeled instructions, each with a branch target label. Execution starts at the label `start` and stops at the label `end`. For every instruction except `start` and `end`, the branch is taken with probability `P` (the same for all instructions); otherwise control falls through to the next instruction. `start` always falls through to the next instruction, and `end` terminates execution. Find the expected number of times a given label `L` is executed.

| Input | T test cases, each: N (3 to 120), P (0.01 to 0.99), target label L, then N lines with `current-label` and `branched-label` |
|---|---|
| Output | `Expected number of times label L is executed is R` with five decimal places |
| Limits | T ≤ 20, N ≤ 120, labels ≤ 9 letters, 0.1 s, 1536 MB, 50000 B source |

### Sample

```
Input:
3
5 .5 B
C start
start start
B C
D C
end end
5 .99 C
start start
A B
B A
C end
end end
3 .5 label
start start
label label
end end

Output:
Expected number of times label B is executed is 4.00000
Expected number of times label C is executed is 1.00000
Expected number of times label label is executed is 2.00000
```

## Idea

Stand on one instruction and ask one question: how many more times will label `L` execute before the program ends? The answer depends only on where control goes next, so every instruction's answer is built from its successors' answers. This is like a row of dominoes where some dominoes point back at earlier ones, so the whole row must be solved together: collect the answers into N linear equations and solve them with Gaussian elimination.

Write `E[i]` for the expected number of future executions of `L` when control is about to execute instruction i, counting i itself when its label is `L`. At i, control runs exactly one successor: the branch target with probability `P`, or the next instruction with probability `1-P`. `start` always runs the next instruction, and `end` runs nothing. So `E[i] = [s_i == L] + P E[b_i] + (1-P) E[i+1]`, and the answer is `E[start]` because control starts there. Reading the row labeled `L` instead gives the count from the moment `L` is reached, which ignores the chance that `L` is skipped.

## Why It Works

1. Define `E[i]` as the expected number of future executions of label `L` when instruction i is about to run, counting i's own execution when its label is `L`.
2. From i, exactly one instruction runs next: the branch target with probability `P` or the next instruction with probability `1-P`. `start` always runs the next instruction and `end` stops, which fixes the two special rows.
3. Conditioning on that next instruction gives `E[i] - P E[b_i] - (1-P) E[i+1] = [s_i == L]`. The same equation covers a self-loop or a branch that lands on the next instruction: both coefficients accumulate on one column.
4. All N equations form a linear system `Ax = b`. Gaussian elimination with partial pivoting solves it in `O(N^3)`.
5. Control starts at `start`, so the answer is `E[start]`. The row labeled `L` holds `E[L]`, the count starting from `L` itself, so it is larger whenever `L` can be skipped.

### Worked example (sample case 1)

Label `B` at position 2 is the target. P = 0.5. Each row asks: how many future `B` executions from here?

| i | label | Equation |
|---|---|---|
| 0 | C | `E[0] - E[1] = 0` |
| 1 | start | `E[1] - E[2] = 0` |
| 2 | B | `E[2] - 0.5 E[0] - 0.5 E[3] = 1` |
| 3 | D | `E[3] - 0.5 E[0] - 0.5 E[4] = 0` |
| 4 | end | `E[4] = 0` |

From the first two rows: `E[0] = E[1] = E[2]`. Substituting into row 2 gives `E[2] - 0.5 E[2] - 0.5 (0.5 E[2]) = 1`, so `0.25 E[2] = 1` and `E[2] = 4`. Control starts at instruction 1, so the answer is `E[1] = 4`. Here rows 0, 1 and 2 happen to agree; in a program that can skip `B`, only the start row is the answer.

## Code

```cpp
const int flushBufferSize = 1 << 17;
```

I/O buffer size: 128 KiB. The entire output for a test batch fits in one buffer, so flushing happens at most once.

```cpp
#include <cstdio>
#include <cstring>
#include <cmath>
```

Standard library: C-style IO (no iostream overhead), string comparison for labels, math for fabs.

```cpp
const int maxN = 125;
const double epsilon = 1e-12;
```

N ≤ 120; buffer the dimension with a safety margin. Epsilon below which a pivot is treated as zero.

```cpp
void writeString(const char* text)
```

Buffered string output: copy characters into `outputBuf`, flush when it would overflow.

```cpp
void writeDouble(double value, int precision)
```

Buffered fixed-point output: delegate to `snprintf` for the formatted number, then copy into the output buffer.

```cpp
int findLineByLabel(const char* label)
```

Linear scan over the labels array to map a branch target name to its row index. N ≤ 120, so a scan per lookup is fine.

```cpp
void solveSystem()
```

Gauss–Jordan elimination with partial pivoting. For each column `col`: find the row with the largest absolute value in column `col` among rows `col..n-1`, swap it to the pivot position, normalize the pivot row, then eliminate column `col` from every other row. Columns whose pivot falls below `epsilon` are skipped (the system is well-posed, so this never skips a needed pivot on valid inputs).

```cpp
      if (strcmp(labels[i], "end") == 0) {
        matrix[i][i] = 1.0;
        matrix[i][instructionCount] = (strcmp(labels[i], targetLabel) == 0) ? 1.0 : 0.0;
```

`end` row: `E[i] = [s_i == L]`. Nothing runs after `end`, so it is counted once and then stops.

```cpp
      } else if (strcmp(labels[i], "start") == 0) {
        matrix[i][i] = 1.0;
        if (i + 1 < instructionCount) matrix[i][i + 1] = -1.0;
        matrix[i][instructionCount] = (strcmp(labels[i], targetLabel) == 0) ? 1.0 : 0.0;
```

`start` row: `E[i] - E[i+1] = [s_i == L]`. Start always runs the next instruction.

```cpp
      } else {
        matrix[i][i] = 1.0;
        int branchIndex = findLineByLabel(branchLabels[i]);
        if (branchIndex >= 0) matrix[i][branchIndex] -= branchProb;
        if (i + 1 < instructionCount) matrix[i][i + 1] -= 1.0 - branchProb;
        matrix[i][instructionCount] = (strcmp(labels[i], targetLabel) == 0) ? 1.0 : 0.0;
```

General instruction: `E[i] - P E[b_i] - (1-P) E[i+1] = [s_i == L]`. Subtract the two successor coefficients; if they land on the same column (branch target equals next), the subtraction accumulates.

```cpp
    int startIndex = findLineByLabel("start");
    int targetIndex = findLineByLabel(targetLabel);
    double result = 0.0;
    if (startIndex >= 0 && targetIndex >= 0) result = answer[startIndex];
```

Control starts at the `start` line, so its expected count is the answer. `E` at the target line would be the count from the moment that line is reached, which is larger when the label can be skipped. The target's row is read only to confirm the label exists; an unknown label prints 0.00000 instead of reading out of bounds.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read + build matrix | O(N) | O(N^2) |
| Gauss–Jordan | O(N^3) | O(N^2) |
| Output | O(N) | O(N + output size) |

N ≤ 120, so N³ ≈ 1.7 million floating-point operations. With T ≤ 20, total is under 35 million, far below the 0.1 s limit. A naive per-step simulation would never converge for programs with cycles; the direct linear solver finishes in bounded time.