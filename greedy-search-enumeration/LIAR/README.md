# LIAR — Truth or not (SPOJ)

<https://www.spoj.com/problems/LIAR/>

## Problem

Each student in a class is either truthful (always tells the truth) or a liar (makes at least one false statement). Every student gives an opinion about every student: `T` means "that student is truthful", `L` means "that student is a liar". Find the smallest and largest possible number of liars that match all statements, or report a paradox when no assignment exists.

**Input:** `T` test cases (`T <= 50`). Each test case starts with `N` (`N <= 70`) followed by `N` lines of exactly `N` characters from `{T, L}`.

**Output:** `Class Room#<i> contains atleast <A> and atmost <B> liars`, or `Class Room#<i> is paradoxical`.

| Constraint | Value |
|---|---|
| Students per class | ≤ 70 |
| Test cases | ≤ 50 |
| Time limit | 1 s |
| Source limit | 50000 B |
| Memory limit | 1536 MB |

### Sample

| Input | Output |
|---|---|
| `1` | `Class Room#1 contains atleast 2 and atmost 2 liars` |
| `3` | |
| `TLL` | |
| `LLL` | |
| `LLL` | |

## Idea

Pick one student as a candidate truth-teller, read the honest opinion off their row, and check every other student against it — if someone contradicts the pattern, that candidate is wrong. This is an exhaustive search over the `N` candidates (O(N³) with N ≤ 70).

When every student has at least one `T` in their row, the all-liar assignment is also valid (each student's `T` is their one required lie). The answer is the union of the all-liar count and every valid single-truth-teller assignment.

## Why It Works

The problem has two types of assignments:

1. **All liars.** A liar must make at least one false statement. If every student were a liar, the truth would be `L L ... L`. A student who says `T` about someone has made a false statement (the truth is `L`) — one lie is enough. A student who says `L` about everyone made zero false statements, so the all-liar assignment fails. The check is: does every row contain at least one `T`?

2. **At least one truth-teller.** Suppose student `p` is truthful. Then `p`'s row is the ground truth: if `p` says `T` about student `j`, then `j` is truthful; if `p` says `L`, then `j` is a liar. Now check each student `i`:

   - If `i`'s row matches `p`'s row exactly, then `i` could be truthful (same opinion as the truth-teller). For `i` to be truthful, `p` must say `T` about `i`.
   - If `i`'s row differs from `p`'s row, then `i` must be a liar (their opinion contradicts the truth at least once). For `i` to be a liar, `p` must say `L` about `i`.

   If `p` fails either condition for any `i`, `p` cannot be a truth-teller. If `p` passes, count the number of `L` entries in `p`'s row — that is the number of liars in this assignment.

The min and max liar counts over all valid assignments (all-liars plus each valid `p`) are the answer.

### Worked example

Statements: `["TLL", "LLL", "LLL"]` (N=3).

**All liars?** Every row has at least one `T` (row 0 has `T`). Yes, all-liar works. Liars = 3.

**Candidate p=0 (truthful).** Truth = [T, L, L].

| i | row[i] | matches row[0]? | need p[i] | p[i] | Liar? |
|---|---|---|---|---|---|
| 0 | TLL | yes (self) | T | T | No |
| 1 | LLL | no | L | L | Yes |
| 2 | LLL | no | L | L | Yes |

Liars = 2. Candidate passes.

**Candidate p=1:** p says L about self → skip.

**Candidate p=2:** p says L about self → skip.

Valid liar counts: {3, 2}. Min = 2, Max = 2.

## Code

```cpp
// All-liar check: every row must have at least one T
bool allLiarsPossible = true;
for (int i = 0; i < studentCount && allLiarsPossible; i++) {
  bool hasTruth = false;
  for (int j = 0; j < studentCount; j++)
    if (statements[i][j] == 'T') { hasTruth = true; break; }
  if (!hasTruth) allLiarsPossible = false;
}
// When all liars work, set both bounds to N
if (allLiarsPossible) { minLiars = maxLiars = studentCount; }
```

Enumerate every candidate truth-teller whose diagonal is `T`:

```cpp
for (int pivot = 0; pivot < studentCount; pivot++) {
  if (statements[pivot][pivot] == 'L') continue; // liar can't be truth-teller
  bool consistent = true;
  for (int i = 0; i < studentCount && consistent; i++) {
    bool sameRow = true;
    for (int j = 0; j < studentCount; j++)
      if (statements[i][j] != statements[pivot][j]) { sameRow = false; break; }
    // Row matches truth-teller → student is truthful, else liar
    if (sameRow) { if (statements[pivot][i] != 'T') consistent = false; }
    else         { if (statements[pivot][i] != 'L') consistent = false; }
  }
  if (consistent) {
    int liarCount = 0;
    for (int k = 0; k < studentCount; k++)
      if (statements[pivot][k] == 'L') liarCount++;
    // Update bounds
    if (liarCount < minLiars) minLiars = liarCount;
    if (liarCount > maxLiars) maxLiars = liarCount;
  }
}
```

Block output to avoid per-line overhead on the judge:

```cpp
const int flushBufferSize = 1 << 17;
char outputBuf[flushBufferSize];
int outputPos;
void flushOutput() { fwrite(outputBuf, 1, outputPos, stdout); outputPos = 0; }
void writeInt(int value) { /* format into outputBuf, flush when full */ }
```

## Complexity

| Phase | Time | Space |
|---|---|---|
| All-liar check | O(N²) | O(1) |
| Per candidate | O(N²) per candidate | O(N²) for the matrix |
| **Total** | **O(N³)** = 343k operations at N=70 | **O(N²)** = 4.9 KB for the matrix |

The naive approach (trying all 2^N truth assignments) would be O(2^N) — infeasible for N=70. The insight that a single truth-teller's row determines the entire assignment collapses the search space to N candidates.