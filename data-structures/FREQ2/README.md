# FREQ2 - Most Frequent Value (SPOJ)

<https://www.spoj.com/problems/FREQ2/>

## Problem

A static array of n integers receives q range queries; for each range [i, j] report how many times the most frequent value occurs among `ai ... aj`.

| item | bound |
|---|---|
| array size n | 1 to 100000 |
| queries q | 1 to 100000 |
| values ai | 0 to 100000 |
| judge limit | 0.1 to 1 s, 1536 MB |

Sample input:

```
5 3
1 2 1 3 3
0 2
1 2
0 4
```

Sample output:

```
2
1
2
```

The ranges are short here, but a query may span all 100000 positions.

## Idea

The queries are offline, so answer them in an order that keeps consecutive ranges close: sort them along a Hilbert curve, then slide two pointers over the array. Each pointer move adds or removes one element, updating the count of that value and a histogram of how many values have each count.

The current answer is the largest count whose histogram bucket is non-empty. A removal can only lower it by one, so it is repaired with a single check instead of a scan.

A direct scan counts every value in every range, which costs O(n) per query. Sharing one window across all queries pays each pointer move once.

## Why It Works

1. Sliding one position in or out changes exactly one value's count, so both the per-value counts and the count histogram update in constant time.
2. The largest non-empty histogram bucket is exactly the maximum frequency of the current window.
3. Hilbert ordering bounds the total pointer travel by O(n sqrt(q)) instead of O(n q) for independently scanned ranges.
4. Answers are written to the slot of the original query index, so output order matches input order.
5. Values are bounded by 100000, so a flat array replaces any map or hash table.

| term | meaning |
|---|---|
| `valueFrequency[v]` | occurrences of value v in the current window |
| `frequencyFrequency[f]` | how many values occur exactly f times |
| `best` | largest non-empty frequency |
| `order` | Hilbert key used only for sorting |

## Code

**Hilbert key.** Each query gets a locality-preserving key over the 17-bit coordinate square.

```cpp
unsigned long long hilbertOrder(int x, int y, int power, int rotation) {
  if (power == 0) return 0;
  int half = 1 << (power - 1);
  int segment;
  if (x < half) {
    segment = y < half ? 0 : 3;
  } else {
    segment = y < half ? 1 : 2;
  }
  segment = (segment + rotation) & 3;
  const int rotationDelta[4] = {3, 0, 0, 1};
  int nextRotation = (rotation + rotationDelta[segment]) & 3;
```

**Window growth.** Adding an element moves one value up one frequency bucket.

```cpp
    while (currentRight < right) {
      currentRight++;
      int value = values[currentRight];
      int count = valueFrequency[value];
      valueFrequency[value] = count + 1;
      if (count > 0) frequencyFrequency[count]--;
      frequencyFrequency[count + 1]++;
      if (count + 1 > best) best = count + 1;
    }
```

**Window shrink.** Removing an element can empty the top bucket, which lowers the answer by at most one.

```cpp
      int value = values[currentRight];
      int count = valueFrequency[value];
      valueFrequency[value] = count - 1;
      frequencyFrequency[count]--;
      if (count > 1) frequencyFrequency[count - 1]++;
      if (count == best && frequencyFrequency[count] == 0) best--;
      currentRight--;
```

Input is parsed from one buffered read and answers are flushed in blocks, so the tight judge limit is spent on pointer moves rather than I/O.

## Complexity

| phase | time | space |
|---|---|---|
| sort queries | O(q log q) | O(q) |
| Hilbert keys | O(q log n) | O(q) |
| pointer sweep | O(n sqrt(q)) | O(n + max ai) |

| measure | Big O |
|---|---|
| time | O(q log q + n sqrt(q)) |
| space | O(n + q + max ai) |

The sweep dominates: every pointer move is O(1), and the Hilbert order keeps the number of moves near n sqrt(q) instead of n q.
