# FTOUR2 - Free Tour II (SPOJ)

<https://www.spoj.com/problems/FTOUR2/>

## Problem

A tree of N places has one interest value per road, and M places are crowded. Find a simple path between two places that visits at most K crowded places and has the largest total interest. The two ends may coincide, so 0 is always available.

The input is one case: a line `N K M`, then M lines with crowded place ids, then N-1 lines `a b i` describing a road of interest i. Print the maximum total interest.

| item | bound |
|---|---|
| places N | 1 to 200000 |
| crowded places M | 0 to N |
| allowed crowded places K | 0 to M |
| road interest i | -10000 to 10000 |
| judge limit | 0.1 s to 1 s, 1536 MB |

Sample:

```
8 2 3
3
5
7
1 3 1
2 3 10
3 4 -2
4 5 -1
5 7 6
5 6 5
4 8 3
```

Output:

```
12
```

## Idea

Split the tree at a balanced node and charge every path to the node where its two arms meet. A path is then one arm plus another arm from a different branch, and no path is counted twice.

The algorithm is centroid decomposition. At each centroid, each remaining branch is walked once and every node records the pair (crowded count, interest sum) of its path to the centroid. A bucket sort orders the records by crowded count. The two-pointer sweep joins an arm with the best arm of a different branch while the combined crowded count stays within K. A prefix table of the best two branch sums answers each partner query in O(1). An arm costs O(1) to record and O(1) to query after the sort. Trying every pair of endpoints instead costs O(N^2), which is too slow for 200000 places.

## Why It Works

1. Removing a centroid leaves components of at most half the tree, so a place sits in O(log N) decomposition levels.
2. Each simple path meets exactly one first centroid, and at that centroid its ends lie in different branches, or one end is the centroid.
3. Joining two arms of different branches through the centroid builds a simple path, with crowded count `countA + countB - base`.
4. The prefix table keeps the best and second-best arm sums with distinct branches, so the best partner of an arm is read in O(1).

| term | meaning |
|---|---|
| `count` | crowded places on an arm, centroid included |
| `sum` | interest total of an arm |
| `base` | 1 when the centroid is crowded, else 0 |
| `component` | branch the arm enters |

Worked example, script-generated from the sample at centroid 4 with K = 2:

| count | sum | component | node |
|---|---|---|---|
| 0 | 3 | 3 | 8 |
| 1 | -2 | 1 | 3 |
| 1 | -1 | 1 | 1 |
| 1 | -1 | 2 | 5 |
| 1 | 4 | 2 | 6 |
| 1 | 8 | 1 | 2 |
| 2 | 5 | 2 | 7 |

The best pair is the arm to node 6 (count 1, sum 4, component 2) with the arm to node 2 (count 1, sum 8, component 1). Their crowded counts give 1 + 1 - 0 = 2, and their sums give 4 + 8 = 12.

## Code

The centroid walk enters any part larger than half:

```cpp
            if (part > total / 2) {
                heavy = next;
                break;
            }
```

Counts are bounded by the component size, so a bucket pass orders the arms in linear time:

```cpp
        int count = pathList[index].count;
        countBucket[count]++;
        if (count > maxCount) maxCount = count;
```

The right pointer only moves left, so one sweep answers every arm:

```cpp
        while (right >= 0 &&
               sortedPaths[index].count + sortedPaths[right].count - base > crowdedLimit) {
            right--;
        }
```

## Complexity

| phase | time | space |
|---|---|---|
| centroid search | O(N log N) | O(N) |
| arm collection | O(N log N) | O(N) |
| bucket sort | O(N log N) | O(N) |
| partner sweep | O(N log N) | O(N) |

| measure | Big O |
|---|---|
| time | O(N log N) |
| space | O(N) |

The naive form tries every pair of endpoints, O(N^2) time.
