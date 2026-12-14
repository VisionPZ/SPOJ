# SSHUFFLE - String Shuffle (SPOJ)

<https://www.spoj.com/problems/SSHUFFLE/>

## Problem

Given three lowercase strings A, B and C, count the ways C can be built by shuffling a subsequence of A with a subsequence of B. A way fixes the positions used in A and in B and the interleaving that merges them into C.

| item | bound |
|---|---|
| test cases t | unbounded in the statement |
| length of A, B, C | 1 to 60 |
| answer | may exceed 64 bits (at most 52 digits) |

Sample:

```
3
abc abc abc
aa aa aa
abbcd bccde abcde
```

Output:

```
8
10
18
```

## Idea

Let `f(k, i, j)` be the number of ways to match the first k characters of C so that the next unused position is i in A and j in B. Matching `C[k]` to some `A[p]` with `p >= i` and `A[p] == C[k]` moves the state to `(k+1, p+1, j)`; symmetrically for B. Summing over all p is a prefix sum over i, so one layer costs `O(|A||B|)`.

Counts are stored as four 64-bit words, because `sum_k C(60,k)^3 = 9335820839234900341801874941505651655209845943814400` needs 173 bits.

## Why It Works

1. Any way is exactly a sequence of match positions, one per character of C, strictly increasing inside A and inside B.
2. The state `(i, j)` keeps the next usable position in each string, so a match at `p >= i` is precisely a legal continuation, and every way has one unique sequence of states.
3. The prefix sum over predecessors aggregates all histories whose next position is at most p; each history lands in a distinct new state `(p+1, j)`, so nothing is counted twice.
4. After all of C is matched the state records the last used positions; unused suffixes of A and B are not part of a way, so summing every final state counts each way once.
5. Addition is exact on the fixed-width words, so no overflow can change a count.

| term | meaning |
|---|---|
| `current[i][j]` | ways for the matched prefix with next positions i, j |
| `following` | the same table for the next character of C |
| `running` | prefix sum of `current` along one axis |

## Code

```cpp
void addTo(Number &target, const Number &source) {
  unsigned __int128 carry = 0;
  for (int index = 0; index < kWords; index++) {
    unsigned __int128 sum =
        static_cast<unsigned __int128>(target.word[index]) + source.word[index] + carry;
    target.word[index] = static_cast<unsigned long long>(sum);
    carry = sum >> 64;
  }
}
```

```cpp
      std::memset(running, 0, sizeof(Number) * (secondLen + 1));
      for (int row = 0; row <= firstLen; row++) {
        for (int column = 0; column <= secondLen; column++) {
          addTo(running[column], current[row][column]);
        }
        if (row < firstLen && first[row] == target) {
          for (int column = 0; column <= secondLen; column++) {
            addTo(following[row + 1][column], running[column]);
          }
        }
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(\|A\| \|B\| \|C\|) word additions | O(\|A\| \|B\|) numbers |
| whole input | O(sum over cases) | O(1) beyond the tables |

| measure | Big O |
|---|---|
| time | \|A\| \|B\| \|C\| per case, each step four 64-bit words |
| space | two 61 x 61 tables of four-word counters |
