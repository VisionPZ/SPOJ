# KOILINE - Line (SPOJ)

<https://www.spoj.com/problems/KOILINE/>

## Problem

N people stand in one line. For the person at position i, S[i] counts the people in front with height shorter than or equal to that person's height. Given the N heights as a multiset and the sequence S, rebuild the line from front to back.

Input: N on the first line, then N lines with one height each, then S as N integers on one line.

Output: N lines, the height of the person at each position from front to back.

| item | bound |
|---|---|
| N | 1 to 100000 |
| height H | 1 to 2×10^9 |
| time limit | 0.703 s to 1 s |

Sample input:

```
12
120
167
163
172
145
134
182
155
167
120
119
156
0 1 0 0 3 2 6 7 4 6 9 4
```

Sample output:

```
134
167
120
119
156
120
167
182
155
163
172
145
```

## Idea

Read the line from the back, like crossing names off a sorted list. The last person has everybody else in front, so among all N heights exactly S[N]+1 people are at most as tall, counting the person itself. The last height is therefore the (S[N]+1)-th smallest height. Remove it and the same argument applies to position N-1 with the remaining heights. So walk positions from N down to 1 and take the (S[i]+1)-th smallest remaining height each time.

A Fenwick tree over the distinct heights stores how many people of each height remain. Binary lifting finds the k-th smallest in O(log N), and one update removes the chosen person. The naive version scans a sorted list per position, which costs O(N²).

## Why It Works

1. At position i, the remaining multiset holds exactly the people at positions 1 to i.
2. Among them, exactly S[i]+1 have height at most H[i]: the S[i] counted people in front plus person i.
3. So H[i] is the (S[i]+1)-th smallest of the remaining multiset, and the choice is forced.
4. Removing that person and moving one step left repeats the same argument until the line is complete.
5. Equal heights are safe: the rank picks a height value, and people with equal height are interchangeable in the output.

| term | meaning |
|---|---|
| `rankInFront[i]` | S[i], people in front with height at most H[i] |
| `order` | S[i]+1, the rank to select among remaining heights |
| `fenwick` | counts of remaining people per distinct height |
| `distinctHeights` | the sorted unique heights |

Worked example on the sample, last steps first:

| position | S[i] | rank | remaining sorted heights | pick |
|---|---|---|---|---|
| 12 | 4 | 5 | 119 120 120 134 145 155 156 163 167 167 172 182 | 145 |
| 11 | 9 | 10 | 119 120 120 134 155 156 163 167 167 172 182 | 172 |
| 10 | 6 | 7 | 119 120 120 134 155 156 163 167 167 182 | 163 |
| 9 | 4 | 5 | 119 120 120 134 155 156 167 167 182 | 155 |
| 8 | 7 | 8 | 119 120 120 134 156 167 167 182 | 182 |

Each row removes one height, and the remaining list shrinks by one.

## Code

Compress the heights and count how many people carry each distinct height:

```cpp
  std::vector<int> sortedHeights(heights);
  std::sort(sortedHeights.begin(), sortedHeights.end());
```

Build the Fenwick tree from those counts in linear time:

```cpp
  for (int index = 1; index <= distinctCount; index++) {
    fenwick[index] = multiplicities[index - 1];
  }
```

Select the (S[i]+1)-th smallest remaining height by walking powers of two down the tree:

```cpp
    int order = rankInFront[position] + 1;
    int valueIndex = 0;
    for (int step = highestStep; step > 0; step >>= 1) {
      int next = valueIndex + step;
      if (next <= distinctCount && fenwick[next] < order) {
        valueIndex = next;
        order -= fenwick[next];
      }
    }
```

Remove the chosen person so the next position sees the smaller multiset:

```cpp
    for (int index = chosenIndex; index <= distinctCount; index += index & -index) {
      fenwick[index]--;
    }
```

Print one height per line:

```cpp
  for (int position = 0; position < personCount; position++) {
    std::printf("%d\n", answer[position]);
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| sort and compress the heights | O(N log N) | O(N) |
| build the Fenwick tree | O(N) | O(N) |
| N selections with binary lifting | O(N log N) | O(N) |
| N removals | O(N log N) | O(N) |
| output | O(N) | O(N) |

| measure | Big O |
|---|---|
| time | O(N log N) |
| space | O(N) |

A direct scan for each rank would be O(N²) time, which is too slow at N = 100000.
