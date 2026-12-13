# GNYR04H — Mr Young's Picture Permutations (SPOJ)

<https://www.spoj.com/problems/GNYR04H/>

## Problem

Count the arrangements of N students into k rows (k at most 5, N at most 30) so that heights decrease left to right and back to front. Each test gives the row count k and the row lengths from back to front; a row count of 0 ends the input.

| item | bound |
|---|---|
| rows k | at most 5 |
| students N | at most 30 |
| answer | fits unsigned 32-bit |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
1
30
5
1 1 1 1 1
3
3 2 1
4
5 3 3 1
5
6 5 4 3 2
2
15 15
0
```

Output:

```
1
1
16
4158
141892608
9694845
```

## Idea

The arrangements are standard Young tableaux: fill the row cells with 1..N so every row and column increases. Think of stacking plates: each row holds a prefix of the taller row behind it.

The count is built by how many cells are filled per row, never by which height sits where. A state `(a0, a1, a2, a3, a4)` records the filled count of each row, and it stays non-increasing from the back row to the front row. Each state sums the states one cell smaller in a row that keeps the shape valid. The table holds at most `7^5 = 16807` states per test, so every test is cheap. The closed-form hook length formula is not used because `30!` needs big integers, while this table stays in 64-bit words.

## Why It Works

1. After the heights 1..t are placed, the filled cells form a Young diagram: row i holds `a_i` cells with `a0 >= a1 >= ...`.
2. Height t+1 can enter row i only when row i is not full and row i does not become longer than row i-1.
3. Running the step backwards, the last placed height left row i exactly when `a_i > a_{i+1}`.
4. Every arrangement ends in exactly one such row, so summing over the legal rows counts each arrangement once.
5. The base state of zero cells has one filling, the empty one, and the answer is the full state.

| term | meaning |
|---|---|
| `lengths[i]` | row length, sorted longest first |
| `ways[state]` | fillings of that partial diagram |
| answer | `ways` at the full row lengths |

For rows 3, 2, 1 the recurrence gives `ways(3,2,1) = ways(2,2,1) + ways(3,1,1) + ways(3,2,0) = 5 + 6 + 5 = 16`, matching the sample.

## Code

Flat index of a state, one multiplier per row:

```cpp
        auto position = [&width](int a0, int a1, int a2, int a3, int a4) -> size_t {
            return ((((static_cast<size_t>(a0) * width[1] + static_cast<size_t>(a1)) * width[2] +
                      static_cast<size_t>(a2)) * width[3] + static_cast<size_t>(a3)) * width[4] +
                    static_cast<size_t>(a4));
        };
```

The recurrence: a row may give back its last cell only when it stays strictly longer than the next row:

```cpp
                            const int filled[5] = {a0, a1, a2, a3, a4};
                            unsigned long long sum = 0;
                            for (int row = 0; row < 5; ++row) {
                                if (filled[row] == 0) {
                                    continue;
                                }
                                if (row + 1 < 5 && filled[row] <= filled[row + 1]) {
                                    continue;
                                }
                                int previous[5] = {a0, a1, a2, a3, a4};
                                --previous[row];
                                sum += ways[position(previous[0], previous[1], previous[2],
                                                     previous[3], previous[4])];
                            }
```

The answer is the full state, printed as one decimal line:

```cpp
        std::printf("%llu\n", ways[position(lengths[0], lengths[1], lengths[2], lengths[3],
                                           lengths[4])]);
```

## Complexity

| phase | time | space |
|---|---|---|
| one test | O(prod(n_i+1) * 5) | O(prod(n_i+1)) |
| all tests | sum over tests | reused per test |

| measure | Big O |
|---|---|
| time | O(prod(n_i+1) * k) per test, at most 16807 * 5 |
| space | O(prod(n_i+1)), at most 16807 counters |

The naive alternative, enumerating all N! orders, is hopeless at N = 30; the table instead costs one addition per state and row.
