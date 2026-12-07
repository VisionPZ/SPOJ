# ADAMOLD — Ada and Mold (SPOJ)

<https://www.spoj.com/problems/ADAMOLD/>

## Problem

A row of N vegetables each carries a bloom value. Cut the row at K places, which makes K + 1 contiguous groups. A group's mold value is the sum of the XOR of every pair of plants inside it. Output the smallest total mold value over every choice of cuts.

The first line holds N and K. The next lines hold the N bloom values. Output one integer, the smallest total, which can exceed 32 bits.

| item | bound |
|---|---|
| vegetables N | 2 to 5000 |
| separators K | 1 to N - 1 |
| bloom value | 0 to 10^9 |
| judge limit | 5000 ms, 1536 MB |

Sample input:

```
6 1
1 2 3 4 5 6
```

Sample output:

```
12
```

## Idea

Cutting the row is like slicing a loaf: each slice pays for every pair of plants inside it, and a slice with one plant pays nothing. The best place for the last cut never moves backward as the row grows, so a narrow band of splits finds it.

The program builds a table of the mold value of every interval, then runs one dynamic program row per group count. Each row is filled by divide and conquer: it solves the middle end of the row, then passes the chosen split to the left half as a right bound and to the right half as a left bound.

One split candidate costs one table read. A row costs about N log N reads, and the table costs N(N + 1)/2 additions. A plain scan of every split in every row costs N squared reads per row.

Takeaway: one interval table plus a monotone split search carries the largest legal row.

## Why It Works

1. XOR is a sum over bits, so a group pays 2^b times its number of one-zero pairs at bit b, summed over every bit.
2. Appending the last plant of an interval adds its XOR with every earlier plant of that interval.
3. One table cell pays the shortened interval plus the new pairs: the cell for end r at l equals the cell for end r - 1 at l, plus the cell for end r at l + 1, minus the cell for end r - 1 at l + 1, plus the XOR of the two ends.
4. `previousCost[splitIndex]` is the best total for the first `splitIndex` plants with one group fewer, so a candidate is that value plus the interval cost from `splitIndex` to the current end.
5. The interval cost obeys the quadrangle inequality: for a <= b <= c <= d, cost(a,c) + cost(b,d) <= cost(a,d) + cost(b,c).
6. The best split therefore stays monotone as the end index grows.
7. `computeLayer` uses that: `bestSplit` becomes a right bound for the left half and a left bound for the right half.
8. When K is at least the number of adjacent unequal pairs, cutting at each change leaves every group constant, so the total is 0.

| term | meaning |
|---|---|
| `intervalCost` | mold value of every interval in one flat array |
| `rowStart` | where the row of intervals ending at one index begins |
| `previousCost` | best total per prefix for the current group count |
| `currentCost` | the same for one group more |
| `computeLayer` | recursive fill of one row over a narrowing band of splits |
| `infiniteCost` | sentinel above every legal total |

The table names every quantity the program carries.

A script trace of the sample with one separator:

| cut after plant | left cost | right cost | total |
|---|---|---|---|
| 1 | 0 | 42 | 42 |
| 2 | 3 | 24 | 27 |
| 3 | 6 | 6 | 12 |
| 4 | 24 | 3 | 27 |
| 5 | 42 | 0 | 42 |

The smallest total is 12, which matches the sample output. The same script reports 12, 7, 2, 1 and 0 for one to five separators, so extra cuts never raise the total.

One cell shows the build rule: the interval holding 1, 2 and 3 pays (1 ^ 2) + (1 ^ 3) + (2 ^ 3) = 3 + 2 + 1 = 6.

## Code

**Input layer.** The whole stream is read in blocks and scanned by index.

```cpp
char inputBlock[inputBlockBytes];
int inputLength = 0;
int inputPosition = 0;

int readByte() {
  if (inputPosition >= inputLength) {
    inputLength = static_cast<int>(fread(inputBlock, 1, inputBlockBytes, stdin));
    inputPosition = 0;
    if (inputLength <= 0) {
      return -1;
    }
  }
  return static_cast<unsigned char>(inputBlock[inputPosition++]);
}

int readInteger() {
  int byte = readByte();
  while (byte != -1 && (byte < '0' || byte > '9') && byte != '-') {
    byte = readByte();
  }
  bool negative = byte == '-';
  if (negative) {
    byte = readByte();
  }
  int value = 0;
  while (byte >= '0' && byte <= '9') {
    value = value * 10 + (byte - 48);
    byte = readByte();
  }
  return negative ? -value : value;
}
```

A non-digit byte ends a number, so wrapped, padded or CRLF input parses the same way.
The sign branch keeps a negative value from being read as a large positive one.
The scanner allocates nothing and reads 64 KiB per call.

**Segment cost table.** One pass over increasing `rightIndex` fills every interval.

```cpp
void buildIntervalCosts() {
  rowStart[0] = 0;
  for (int rightIndex = 1; rightIndex <= bloomCount; ++rightIndex) {
    rowStart[rightIndex] = rowStart[rightIndex - 1] + rightIndex + 1;
  }
  long long cellCount = rowStart[bloomCount] + bloomCount + 2;
  intervalCost = static_cast<long long *>(
      calloc(static_cast<size_t>(cellCount), sizeof(long long)));
  for (int rightIndex = 2; rightIndex <= bloomCount; ++rightIndex) {
    long long *row = intervalCost + rowStart[rightIndex];
    const long long *previousRow = intervalCost + rowStart[rightIndex - 1];
    int32_t lastValue = bloomValues[rightIndex - 1];
    for (int leftIndex = rightIndex - 2; leftIndex >= 0; --leftIndex) {
      row[leftIndex] = previousRow[leftIndex] + row[leftIndex + 1]
          - previousRow[leftIndex + 1]
          + static_cast<long long>(bloomValues[leftIndex] ^ lastValue);
    }
  }
}
```

The inner loop walks `leftIndex` down, so the cell at `leftIndex + 1` already exists.
Each cell is written once, which keeps the pass at N(N + 1)/2 additions.
Every cell is 64 bit, since one interval can pass 2^31.

**Row fill.** Divide and conquer over ends and splits.

```cpp
void computeLayer(int rightLow, int rightHigh, int optLow, int optHigh) {
  if (rightLow > rightHigh) {
    return;
  }
  int middleRight = (rightLow + rightHigh) >> 1;
  int upperSplit = optHigh < middleRight - 1 ? optHigh : middleRight - 1;
  const long long *row = intervalCost + rowStart[middleRight];
  long long bestCost = infiniteCost;
  int bestSplit = optLow;
  for (int splitIndex = optLow; splitIndex <= upperSplit; ++splitIndex) {
    long long candidateCost = previousCost[splitIndex] + row[splitIndex];
    if (candidateCost < bestCost) {
      bestCost = candidateCost;
      bestSplit = splitIndex;
    }
  }
  currentCost[middleRight] = bestCost;
  computeLayer(rightLow, middleRight - 1, optLow, bestSplit);
  computeLayer(middleRight + 1, rightHigh, bestSplit, optHigh);
}
```

The chosen split narrows the band for both halves, which is where the saving comes from.
`upperSplit` keeps one plant for every group already counted.
Deepest recursion is log2(N), so the stack stays small.

**Driver.** One group starts the program, and each pass adds one more.

```cpp
int main() {
  bloomCount = readInteger();
  separatorCount = readInteger();
  if (bloomCount <= 1) {
    fputs("0\n", stdout);
    return 0;
  }
  for (int valueIndex = 0; valueIndex < bloomCount; ++valueIndex) {
    bloomValues[valueIndex] = readInteger();
  }
  int changeCount = 0;
  for (int valueIndex = 1; valueIndex < bloomCount; ++valueIndex) {
    if (bloomValues[valueIndex] != bloomValues[valueIndex - 1]) {
      ++changeCount;
    }
  }
  if (separatorCount >= changeCount || separatorCount >= bloomCount - 1) {
    fputs("0\n", stdout);
    return 0;
  }
  buildIntervalCosts();
  for (int rightIndex = 1; rightIndex <= bloomCount; ++rightIndex) {
    previousBuffer[rightIndex] = intervalCost[rowStart[rightIndex]];
  }
  int totalGroups = separatorCount + 1;
  for (int groupCount = 2; groupCount <= totalGroups; ++groupCount) {
    computeLayer(groupCount, bloomCount, groupCount - 1, bloomCount - 1);
    long long *spareCost = previousCost;
    previousCost = currentCost;
    currentCost = spareCost;
    if (previousCost[bloomCount] == 0) {
      break;
    }
  }
  printf("%lld\n", previousCost[bloomCount]);
  return 0;
}
```

The first row holds the cost of the whole prefix as one group.
The row loop stops as soon as the total reaches 0, because it can never rise.
Rows are swapped by pointer, so no two names share one array.

## Complexity

| phase | time | space |
|---|---|---|
| read and parse | one digit scan | O(N) |
| interval table | N(N + 1)/2 additions | N(N + 1)/2 numbers |
| group rows | K + 1 rows, each O(N log N) reads | two rows |
| output | one number | one write |

| measure | Big O |
|---|---|
| time | O(N squared + K N log N) |
| space | O(N squared) |

At N = 5000 the table holds 12.5 million numbers and the row count reaches 4999.
The plain row scan takes O(K N squared) reads and recomputes interval costs, so it needs far more work.

Takeaway: the table makes every interval cheap, and the monotone split keeps each row near linear.
