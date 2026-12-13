# COLONY - Colony (SPOJ)

<https://www.spoj.com/problems/COLONY/>

## Problem

A Linearian colony starts as one red creature, and every year each creature births an offspring of the opposite color just north of itself. Given a year Y and a position P counted from north to south, decide whether the creature at that position is red or blue.

The input is two lines: the year Y, then the position P. The output is one word, `red` or `blue`.

| item | bound |
|---|---|
| year Y | 0 to 51 |
| position P | 0 to 2^51 - 1 |
| output | one word |

Sample:

```
3
6
```

Output:

```
blue
```

Second sample:

```
51
123456789012345
```

Output:

```
red
```

## Idea

Every creature has one parent, so walk the parent chain upward instead of rebuilding the colony: an odd position is the parent itself, and an even position is an offspring, which flips the color. The trick is that after Y steps the color is red exactly when Y plus the number of set bits of P is even. That costs one bit count, while rebuilding the row doubles its length every year.

## Why It Works

1. In year Y+1, each parent at position i sits at position 2i+1 and its offspring sits just north at position 2i.
2. So the parent of position P in year Y is position P >> 1 in year Y-1.
3. An odd low bit keeps the parent's color; a zero low bit flips it, because that creature is the offspring.
4. After Y shifts the chain reaches the single founder, who is red. The flips are the zero bits among the Y bits of P, which number Y - popcount(P).
5. Red survives an even number of flips, and (Y - popcount(P)) mod 2 equals (Y + popcount(P)) mod 2.

| term | meaning |
|---|---|
| `popcount(P)` | number of set bits in P |
| `Y + popcount(P)` | even means red, odd means blue |

Worked example, generated from the row construction:

```
Year 0: R
Year 1: BR
Year 2: RBBR
Year 3: BRRBRBBR
```

For Y=3 and P=6, P is 110 in binary with two set bits, so 3+2=5 is odd and the answer is blue, matching position 6 of year 3.

## Code

Bit count of the position:

```cpp
  int oneBits = __builtin_popcountll(position);
```

Parity decides the color:

```cpp
  std::printf("%s\n", ((year + oneBits) & 1) == 0 ? "red" : "blue");
```

## Complexity

| phase | time | space |
|---|---|---|
| one query | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | O(1) |
| space | O(1) |

The naive alternative builds the whole row, which is O(2^Y) time and memory.
