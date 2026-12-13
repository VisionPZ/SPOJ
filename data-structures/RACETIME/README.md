# RACETIME - Race Against Time (SPOJ)

<https://www.spoj.com/problems/RACETIME/>

## Problem

N cows hold numbers A[i]. Q operations modify one cow's number or count how many cows in [P, Q] hold a number <= X.

| item | bound |
|---|---|
| N | 1 to 100000 |
| Q | 1 to 50000 |
| A[i] | 1 to 1000000000 |
| X | 0 to 1000000000 |

Sample:

```
4 6
3
4
1
7
C 2 4 4
M 4 1
C 2 4 4
C 1 4 5
M 2 10
C 1 3 9
```

Output:

```
2
3
4
2
```

## Idea

Split the array into blocks of 700 positions. Each block keeps the raw values and a sorted copy of them. A count query scans the two partial blocks element by element and binary-searches the sorted copy of every complete block. An update changes one raw value and repairs the sorted copy with one erase and one insert.

## Why It Works

1. Every position lies in exactly one block, so a range [P, Q] splits into at most two partial blocks and a run of complete blocks, counted once each.
2. The sorted copy of a complete block holds the same multiset as the block, so `upper_bound` returns exactly how many of its elements are <= X.
3. Partial blocks are short (at most 700 positions), so comparing every element there is exact.
4. On update, erasing the old value and inserting the new one keeps each sorted copy equal to its block, so every later query sees the current array.

| term | meaning |
|---|---|
| `kBlockSize` | positions per block, 700 |
| `blocks[b]` | sorted copy of block b |

## Code

```cpp
constexpr int kBlockSize = 700;
```

Update: repair the sorted copy of one block.

```cpp
      block.erase(std::lower_bound(block.begin(), block.end(), oldValue));
      block.insert(std::upper_bound(block.begin(), block.end(), value), value);
```

Complete blocks answer with one binary search each.

```cpp
        for (int block = leftBlock + 1; block < rightBlock; block++) {
          const std::vector<int>& sorted = blocks[static_cast<std::size_t>(block)];
          total += static_cast<int>(std::upper_bound(sorted.begin(), sorted.end(), limit) -
                                    sorted.begin());
        }
```

## Complexity

| phase | time | space |
|---|---|---|
| update | O(B) | O(1) |
| query | O(B + (N / B) log B) | O(1) |
| whole input | O((N + Q) B + Q (N / B) log B) | O(N) |

| measure | Big O |
|---|---|
| time | about O((N + Q) sqrt(N log N)) with B = 700 |
| space | O(N) |
