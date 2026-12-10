# TRIPPL — Balance Triple (SPOJ)
<https://www.spoj.com/problems/TRIPPL/>

## Problem

A tournament has n teams. Every pair of teams plays once and one team wins. A triple of teams is cyclic when its three results form a cycle: A beats B, B beats C, C beats A. For each n, print the largest possible number of cyclic triples among all tournaments on n teams.

The first line gives T, the number of test cases. Each following line gives one team count n. Print one maximum per case, on its own line.

| Item | Bound |
|---|---|
| Test cases | T ≤ 100000 |
| Teams per case | n ≤ 1000000 |
| Time limit | 1000 ms |
| Memory | 1536 MB |
| Source limit | 50000 B |

Sample input:

```
3
3
4
5
```

Sample output:

```
1
2
5
```

## Idea

Leveling the wins across teams works like filling cups to one height; the flattest level leaves the most cyclic triples.

Every triple is either cyclic or transitive. A transitive triple has one team that beats the other two, and that team owns a pair of wins. The total number of wins is fixed at n(n - 1)/2, so the win counts average (n - 1)/2. Moving one win from a team above the average to a team below it never lowers the pair count, so equal win counts minimize the number of pairs.

The program divides the win total by n, takes the quotient q and the remainder r, and counts r teams with q + 1 wins and n - r teams with q wins. It subtracts the pairs of wins from all triples. Each case costs constant time, while searching all tournaments costs exponential time.

Equal win counts turn the whole problem into one division per case.

## Why It Works

1. A triple of teams either cycles or has one team beating the other two.
2. A team with d wins beats C(d, 2) pairs of other teams.
3. Every transitive triple is counted once, at its winning team.
4. Cyclic triples equal all triples minus the sum of C(d, 2) over teams.
5. Win counts sum to n(n - 1)/2, so they differ by at most one, and the balanced split reaches that minimum.

| Term | Meaning |
|---|---|
| `degreeSum` | total wins over all teams |
| `baseDegree` | win count of teams with fewer wins |
| `extraCount` | number of teams with one more win |
| `transitiveCount` | triples having one team that beats both others |
| `triplesOf` | total triples for the current team count |

A trace from `gen.py --trace`:

```
3 teams degrees 2x0 1x3 transitive 0 balanced 1
4 teams degrees 2x2 1x2 transitive 2 balanced 2
5 teams degrees 3x0 2x5 transitive 5 balanced 5
6 teams degrees 3x3 2x3 transitive 12 balanced 8
```

The trace matches the sample values and extends them by one case.

## Code

**Bulk input and integer scanner.** This block reads stdin once and parses integers by index.

```cpp
static std::string inputData;
static std::string outputBuffer;
static size_t scanPosition = 0;

static u64 nextInteger() {
  while (scanPosition < inputData.size() &&
         (inputData[scanPosition] < '0' || inputData[scanPosition] > '9')) {
    ++scanPosition;
  }
  u64 value = 0;
  while (scanPosition < inputData.size() &&
         inputData[scanPosition] >= '0' && inputData[scanPosition] <= '9') {
    value = value * 10 + (u64)(inputData[scanPosition] - '0');
    ++scanPosition;
  }
  return value;
}
```

The scanner skips every byte that is not a digit, then reads the digit run.

**Combination helpers and output buffer.** This block builds counts and buffers answer text.

```cpp
static u128 pairsOf(u64 value) {
  return (u128)value * (value - 1) / 2;
}

static u128 triplesOf(u64 value) {
  return (u128)value * (value - 1) * (value - 2) / 6;
}

static void appendUnsigned(u128 value) {
  char digits[40];
  int length = 0;
  if (value == 0) {
    outputBuffer.push_back('0');
  } else {
    while (value > 0) {
      digits[length++] = (char)('0' + (int)(value % 10));
      value /= 10;
    }
    while (length > 0) {
      outputBuffer.push_back(digits[--length]);
    }
  }
  outputBuffer.push_back('\n');
  if (outputBuffer.size() >= (size_t)(1 << 17)) {
    std::fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
    outputBuffer.clear();
  }
}
```

Both helpers widen to 128 bits before multiplying, so no product overflows.

**Answer loop.** This block handles small cases directly, then applies the degree formula.

```cpp
int main() {
  char chunk[1 << 20];
  size_t received;
  while ((received = std::fread(chunk, 1, sizeof(chunk), stdin)) > 0) {
    inputData.append(chunk, received);
  }
  u64 testCount = nextInteger();
  for (u64 caseIndex = 0; caseIndex < testCount; ++caseIndex) {
    u64 teamCount = nextInteger();
    if (teamCount < 3) {
      appendUnsigned(0);
      continue;
    }
    u128 degreeSum = (u128)teamCount * (teamCount - 1) / 2;
    u64 baseDegree = (u64)(degreeSum / teamCount);
    u64 extraCount = (u64)(degreeSum % teamCount);
    u128 transitiveCount = (u128)extraCount * pairsOf(baseDegree + 1) +
                           (u128)(teamCount - extraCount) * pairsOf(baseDegree);
    appendUnsigned(triplesOf(teamCount) - transitiveCount);
  }
  if (!outputBuffer.empty()) {
    std::fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
  }
  return 0;
}
```

Fewer than three teams give no triples. The remainder counts teams with the higher win count. The final write flushes the last partial block.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Input read | one pass over input bytes | input bytes |
| Degree formula | constant work per case | none |
| Output | one write per 128 KiB block | block buffer |

| Measure | Big O |
|---|---|
| Time | O(T) |
| Space | O(I + B) |

Here T is the number of cases, I is the input size in bytes, and B is the 128 KiB output block.
A naive search over all tournaments costs O(2^(n²)) per case; the degree formula gives each answer in constant time.
