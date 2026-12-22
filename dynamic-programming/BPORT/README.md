# BPORT — Building Ports (SPOJ)

<https://www.spoj.com/problems/BPORT/>

## Problem

Place N ports along a Y-mile stretch of river. Every gap between consecutive ports is a whole number of miles inside its own range. Count the placements whose gaps add up to exactly Y, modulo 1000000007.

The first line holds the number of test cases. Each test case gives N and Y, then N lines with the minimum and maximum gap for ports 1 to N. Output one count per test case.

| Item | Bound |
|---|---|
| Test cases | fewer than 100 |
| Ports N | at most 20 |
| Distance Y | at most 99999 |
| Gap values | non-negative whole miles |
| Judge limit | 308 ms to 1 s, 1536 MB, 50000 B source |

N stays small while Y grows large, so the design works over sums up to Y.

The sample input:

```
1
2 4
0 3
0 3
```

The sample output:

```
3
```

## Idea

Take the smallest possible gap away from every port first. What is left is a plain sharing question: spread the leftover miles among the ports, each with its own cap. It is like handing a fixed pile of sweets to children who each have a maximum: give everyone the minimum first, then share the rest.

The program builds a signed table with a knapsack update and reads the answer off one binomial sum. That is inclusion and exclusion, closed by Vandermonde's identity. Each port costs one pass over at most `extraTarget + 1` entries.

Listing every placement is exponential in N. A plain range table is `O(N * Y)` per case with a heavier inner loop. The signed table needs one subtraction per entry and no window bookkeeping.

The takeaway: subtracting the minimums turns a capped sum into a signed subset sum.

## Why It Works

1. Write each gap as `lo + y` with `0 <= y <= c`. The `y` values then sum to the leftover `S = Y - sum(lo)`.
2. The number of `y` tuples is the coefficient of `x^S` in the product of `1 + x + ... + x^c`.
3. Each factor equals `(1 - x^d) / (1 - x)` with `d = c + 1`. The product becomes `prod(1 - x^d) * (1 - x)^(-N)`.
4. The coefficient of `x^m` in `(1 - x)^(-N)` is `C(m + N - 1, N - 1)`.
5. Multiplying the two series gives the answer as `sum(g[shift] * C(S - shift + N - 1, N - 1))`.
6. The table `g` holds the coefficients of the signed product. The update `g[s] -= g[s - d]` walks `s` downward, so each port is used once.

| Term | Meaning |
|---|---|
| `S` | leftover miles after the minimum gaps |
| `c` | room above the minimum for one gap |
| `d` | `c + 1`, the step of one signed factor |
| `g[shift]` | signed count of port subsets whose steps add to shift |
| `C(m + N - 1, N - 1)` | ways to share m miles among N ports with no cap |
| `answer` | signed sum of `g[shift]` times that binomial |

The table names every quantity the code uses.

A traced run of the sample:

```
N=2  Y=4  gaps=[(0, 3), (0, 3)]
sum of minimum gaps = 0  so leftover S = 4
caps c = [3, 3]  steps d = c+1 = [4, 4]
after step 4: nonzero g = [(0, 1), (4, -1)]
after step 4: nonzero g = [(0, 1), (4, -2)]
shift 0: g=+1 * C(4+1,1)=5 -> +5
shift 4: g=-2 * C(0+1,1)=1 -> -2
answer = 3 (mod 1000000007 = 3)
```

The positive term `5` and the negative term `-2` leave the sample answer `3`.

## Code

**Input scan.** One bulk read, then a hand digit scanner.

```cpp
static int nextInt() {
  int length = (int)inputData.size();
  while (scanPos < length && (inputData[scanPos] < '0' || inputData[scanPos] > '9'))
    ++scanPos;
  int value = 0;
  while (scanPos < length && inputData[scanPos] >= '0' && inputData[scanPos] <= '9') {
    value = value * 10 + (inputData[scanPos] - '0');
    ++scanPos;
  }
  return value;
}
```

The scanner skips any non-digit, so tabs, blank lines and CRLF all parse. It walks the buffer once.

**Factorials.** Binomials are read in constant time from two tables.

```cpp
  vector<int> factorial(maxFactorialIndex + 1);
  vector<int> inverseFactorial(maxFactorialIndex + 1);
  factorial[0] = 1;
  for (int index = 1; index <= maxFactorialIndex; ++index)
    factorial[index] = (int)((long long)factorial[index - 1] * index % MOD);
  inverseFactorial[maxFactorialIndex] = (int)powerMod(factorial[maxFactorialIndex], MOD - 2);
  for (int index = maxFactorialIndex - 1; index >= 0; --index)
    inverseFactorial[index] = (int)((long long)inverseFactorial[index + 1] * (index + 1) % MOD);
```

The inverse table uses one modular power, then runs down from the top.

**Signed table.** One knapsack pass per port.

```cpp
    fill(signCount.begin(), signCount.begin() + extraTarget + 1, 0);
    signCount[0] = 1;
    int reach = 0;
    for (int gapIndex = 0; gapIndex < ports; ++gapIndex) {
      long long stepValue = (long long)gapHigh[start + gapIndex] - gapLow[start + gapIndex] + 1;
      if (stepValue > extraTarget) continue;
      int step = (int)stepValue;
      reach = min(extraTarget, reach + step);
      for (int sum = reach; sum >= step; --sum) signCount[sum] -= signCount[sum - step];
    }
```

The loop starts at `reach`, the largest sum with a possible nonzero entry. A step past the target cannot land on any entry and is skipped.

**Answer sum.** Vandermonde over the signed table.

```cpp
    long long answer = 0;
    int chooseK = ports - 1;
    long long fixedFactor = inverseFactorial[chooseK];
    for (int shift = 0; shift <= extraTarget; ++shift) {
      int coefficient = signCount[shift];
      if (coefficient == 0) continue;
      int top = extraTarget - shift + chooseK;
      long long term = (long long)factorial[top] * fixedFactor % MOD *
                       inverseFactorial[top - chooseK] % MOD;
      answer = (answer + (long long)coefficient * term) % MOD;
    }
    if (answer < 0) answer += MOD;
```

Each term is reduced right away, so the running total never overflows.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read input | `O(input bytes)` | `O(input bytes)` |
| Factorials | `O(M)` | `O(M)` |
| Signed table, per case | `O(N * S)` | `O(S)` |
| Answer sum, per case | `O(S)` | `O(1)` |
| Output | `O(test cases)` | `O(test cases)` |

`M` is the largest `S + N` over all valid cases. The table shows the work for each phase.

| Measure | Big O |
|---|---|
| Time | `O(t * N * Y + max Y)` |
| Space | `O(max Y)` |

Enumerating placements instead costs the product of all gap ranges, which explodes as N grows.
