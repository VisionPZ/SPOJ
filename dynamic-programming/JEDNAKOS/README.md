# JEDNAKOS - Equation (SPOJ)

<https://www.spoj.com/problems/JEDNAKOS/>

## Problem

One equation `A=S` is given. Insert the fewest `+` signs between the digits of `A` so the resulting numbers add up to `S`. Pieces may keep leading zeros, so `025` counts as `25`.

Input: a single line `A=S`, where `A` is a positive integer without leading zeros and `S` is a positive integer.

Output: the smallest number of `+` signs.

| item | bound |
|---|---|
| digits of A | 1 to 1000 |
| S | 1 to 5000 |
| time limit | 1 s |
| memory limit | 1536 MB |
| source limit | 50000 B |

Sample:

```
143175=120
```

Output:

```
2
```

The other two examples behave the same way.

```
5025=30
```

Output `1`.

```
999899=125
```

Output `4`.

## Idea

We slice one long digit strip into pieces whose values add to S. Every piece after the first costs one plus sign, so we minimize the number of pieces.

A plain DP over (prefix length, sum) tries every start point for every piece, which costs O(n^2 * S).

The trick: a piece with leading zeros is worth the same as the shorter piece after them. For a fixed end, starts inside one zero run give identical values. Only the last few nonzero digits can differ, because five real digits already exceed 5000.

So we keep one minimum per zero block and per nonzero block. Each position then costs one pass over the 5001 sums.

Takeaway: group starts by the piece value they produce, and the DP becomes linear in positions times S.

## Why It Works

1. Every split of A is a sequence of pieces, and its plus count is pieces minus one.
2. A piece is at most S, or the sum already overshoots. So its digits after the first nonzero digit number at most four, since S is at most 5000.
3. For a fixed end i, two starts that share the same first nonzero digit produce the same piece value. Starts between two nonzero digits form one block.
4. `dp[i][s]` is the fewest pieces covering the first i digits with sum s. Each transition adds one piece to the best value of a block.
5. Blocks older than the last few nonzero digits exceed S and are dropped.

| term | meaning |
|---|---|
| `dp[i][s]` | fewest pieces for the first i digits with sum s |
| block value | number formed from a nonzero digit to the current end |
| `acc[s]` | best `dp` over starts inside the open zero run |

Worked example for `143175=120`. One cut never reaches 120:

| split | sum |
|---|---|
| 1+43175 | 43176 |
| 14+3175 | 3189 |
| 143+175 | 318 |
| 1431+75 | 1506 |
| 14317+5 | 14322 |

Two cuts do reach it: `14+31+75 = 120`, so the answer is 2.

## Code

Read the equation; the left side lands in `equation`, the right side in `target`.

```cpp
    if (scanf("%1099[^=]=%d", equation, &target) != 2) return 0;
```

`%[^=]` stops at `=`, so the left side keeps every digit. `%d` then reads S and skips spaces. A failed read exits instead of using garbage.

Combine one block with one more piece.

```cpp
        for (int entry = 0; entry < entryCount; entry++) {
            int value = entryValue[entry];
            const int* block = blocks[entrySlot[entry]];
            for (int sum = 0; sum + value <= target; sum++) {
                if (block[sum] < INF && block[sum] + 1 < cur[sum + value]) {
                    cur[sum + value] = block[sum] + 1;
                }
            }
        }
```

`blocks` holds the best piece count per sum for starts in that block. A new piece costs one, so the code writes `block[sum] + 1` at `sum + value`. The bound `sum + value <= target` keeps the array in range.

Print the plus count.

```cpp
    printf("%d\n", dp[target] - 1);
```

`dp[target]` is the fewest pieces, and plus signs are pieces minus one.

## Complexity

| phase | time | space |
|---|---|---|
| reading | O(n) | O(n) |
| DP | O(n*S) | O(S) |
| total | O(n*S) | O(S) |

| measure | Big O |
|---|---|
| time | O(n*S) |
| space | O(S) |

Here n is at most 1000 and S at most 5000. The naive DP tries every start for every piece, O(n^2 * S). Each position here merges at most five blocks, so the run stays linear in n times S.
