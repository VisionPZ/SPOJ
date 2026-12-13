# BALLOT - Distributing Ballot Boxes (SPOJ)

<https://www.spoj.com/problems/BALLOT/>

## Problem

Each test case gives N cities with populations a1..aN and B ballot boxes.
Every city must receive at least one box, and each city's people are spread as evenly as possible over its boxes.
Minimize the largest number of people in any single box.

Input ends with a line `-1 -1`.
For each case print the minimal possible maximum box population.

| item | bound |
|---|---|
| cities N | 1 to 500000 |
| boxes B | N to 2000000 |
| population ai | 1 to 5000000 |
| judge time | 7.451 s |
| source limit | 50000 B |
| judge memory | 1536 MB |

Sample:

```
2 7
200000
500000

4 6
120
2680
3400
200

-1 -1
```

Output:

```
100000
1700
```

## Idea

Guess a cap M on the people per box.
City i then needs exactly `ceil(ai / M)` boxes, so M is feasible when the sum of those needs is at most B.
Feasibility only gets easier as M grows, so binary search over `[1, max ai]` returns the smallest feasible cap.
The upper bound is always feasible because each city then needs one box and B >= N.

## Why It Works

1. `ceil(ai / M)` is the minimum number of boxes city i can use while keeping each box at or below M.
2. If the sum of those minima is at most B, the spare boxes go anywhere and the assignment stays valid.
3. If the sum exceeds B, no assignment can respect the cap, since each city already uses the fewest boxes possible.
4. The need is non-increasing in M, so the feasible caps form a suffix of `[1, max ai]` and binary search finds its first element.
5. At `M = max ai` every city needs one box and N <= B, so the search range always contains a feasible value.
6. `(a + m - 1) / m` computes `ceil(a / m)` exactly in integer arithmetic.

| term | meaning |
|---|---|
| `M` | candidate cap on people per box |
| `needed` | sum of `ceil(ai / M)` over all cities |
| feasible | `needed <= B` |

For the sample's second case `[120, 2680, 3400, 200]` with B = 6:
at M = 1699 the needs are 1 + 2 + 3 + 1 = 7, which is over B;
at M = 1700 they are 1 + 2 + 2 + 1 = 6, so 1700 is the answer.

## Code

**Checked integer reader over a buffered input.**

```cpp
bool readInt(int &target) {
  int value = readByte();
  while (value == ' ' || value == '\n' || value == '\r' || value == '\t') {
    value = readByte();
  }
  if (value == -1) return false;
  int sign = 1;
  if (value == '-') {
    sign = -1;
    value = readByte();
  }
  int result = 0;
  while (value >= '0' && value <= '9') {
    result = result * 10 + (value - '0');
    value = readByte();
  }
  target = sign * result;
  return true;
}
```

The reader pulls 64 KiB blocks and folds digits into a value, so millions of integers parse without per-token overhead.

**Binary search for the smallest feasible cap.**

```cpp
    int low = 1;
    int high = largest;
    while (low < high) {
      int middle = low + (high - low) / 2;
      long long needed = 0;
      for (int index = 0; index < cityCount; index++) {
        needed += (population[index] + middle - 1) / middle;
        if (needed > boxCount) break;
      }
      if (needed <= boxCount) {
        high = middle;
      } else {
        low = middle + 1;
      }
    }
    std::printf("%d\n", low);
```

The loop keeps the answer in `[low, high]`. When the cap fits, it moves the upper bound down; otherwise it discards the cap and everything below it.
The early break stops a feasibility test as soon as the box count is already exceeded.

## Complexity

| phase | time | space |
|---|---|---|
| read one case | O(N) | O(N) populations |
| one feasibility test | O(N) | O(1) |
| binary search | O(N log A) | O(1) |

| measure | Big O |
|---|---|
| time per case | O(N log A) |
| space | O(N) |

A is the largest city population (at most 5000000), so the search runs about 23 feasibility passes.
