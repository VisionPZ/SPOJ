# KNJIGE - Books (SPOJ)

<https://www.spoj.com/problems/KNJIGE/>

## Problem

A cabinet holds N books in one pile, labelled 1 to N from top to bottom in alphabetical order. A move pulls one book out of the pile and puts it back on top. The task is the minimum number of moves that sorts the pile into (1, 2, ..., N) from top to bottom.

Input: the first line holds N, then N lines each hold one book label. The labels are a permutation of 1..N.

Output: one line with the minimum number of moves.

| item | bound |
|---|---|
| N | up to 300000 |
| book labels | 1..N, each exactly once |
| time limit | 1 s |
| memory limit | 1536 MB |
| source limit | 50000 B |

Sample:

```
3
3
2
1
```

Output:

```
2
```

## Idea

Think of a pile of numbered plates where you may only lift a plate and set it on top. Every plate you never lift keeps its order, so the plates that stay put must already form the correct run at the bottom of the pile. The algorithm records the position of each book, then walks values down from N while their positions keep increasing. The answer is the smallest value in that run minus one.

For each book the work is one array write and one array read, so the cost is linear. A naive approach that simulates moves or searches arrangements costs far more because the pile has N! possible orders.

## Why It Works

1. Books that are never moved keep their relative order, and every moved book ends above them, since each move puts a book on top.
2. In the final pile the bottom books are exactly k, k+1, ..., N for some k. So a set of books that can stay unmoved is a suffix of the sorted order, and it must appear in increasing order from top to bottom.
3. If k..N already appears in that order, move k-1, then k-2, ..., then 1 to the top. Each book lands in its final place, so k-1 moves sort the pile.
4. A larger unmoved set would need a longer suffix in order, which does not exist by definition of k. So k-1 is the minimum.

| term | meaning |
|---|---|
| `position[book]` | index of the book in the pile, counted from the top starting at 0 |
| `expected` | smallest value of the current candidate suffix |
| `expected - 1` | books that must be moved |

Worked example with the pile (1, 2, 5, 3, 4):

| book | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| position | 0 | 1 | 3 | 4 | 2 |

Start with expected = 5. The check `position[4] < position[5]` asks 4 < 2, which fails, so the run is only (5). The answer is 5 - 1 = 4 moves: move 4, 3, 2 and 1 to the top in that order.

## Code

Record where each book sits, reading one label per line:

```cpp
  std::vector<int> position(bookCount + 1);
  for (int index = 0; index < bookCount; index++) {
    int book;
    if (std::scanf("%d", &book) != 1) return 0;
    position[book] = index;
  }
```

Shrink the candidate suffix while the positions stay increasing, then print its moves:

```cpp
  int expected = bookCount;
  while (expected > 1 && position[expected - 1] < position[expected]) {
    expected--;
  }
  std::printf("%d\n", expected - 1);
```

## Complexity

| phase | time | space |
|---|---|---|
| read the pile | O(N) | O(N) |
| scan the suffix | O(N) | O(1) |
| total | O(N) | O(N) |

| measure | Big O |
|---|---|
| time | linear in the number of books |
| space | one position array of N + 1 entries |

A simulation of moves or a search over arrangements would cost at least O(N!) time, so the linear scan wins by a wide margin.
