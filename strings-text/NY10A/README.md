# NY10A - Penney Game (SPOJ)

<https://www.spoj.com/problems/NY10A/>

## Problem

For each dataset, count how many times each of the eight three-coin
sequences (TTT, TTH, THT, THH, HTT, HTH, HHT, HHH) appears in a sequence of
40 coin tosses. Occurrences may overlap.

| item | bound |
|---|---|
| datasets P | 1 to 1000 |
| tosses per dataset | 40 |

Sample:

```
4
1
HHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHH
2
TTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT
3
HHTTTHHTTTHTHHTHHTTHTTTHHHTHTTHTTHTTTHTH
4
HTHTHHHTHHHTHTHHHHTTTHTTTTTHHTTTTHTHHHHT
```

Output:

```
1 0 0 0 0 0 0 0 38
2 38 0 0 0 0 0 0 0
3 4 7 6 4 7 4 5 1
4 6 3 4 5 3 6 5 6
```

## Idea

Slide a window of three characters over the tosses and index an array of
eight counters by treating H as a 1 bit: the triple maps to a number 0..7 in
the required output order. Print the dataset number followed by the eight
counters.

## Why It Works

1. Every window of length three is exactly one of the eight triples, so the
   3-bit encoding covers them all with no collisions.
2. Advancing the window by one character counts overlapping occurrences,
   which is what the statement asks for.
3. The encoding order (first character is the 4 bit) matches the required
   TTT, TTH, THT, THH, HTT, HTH, HHT, HHH order.

| term | meaning |
|---|---|
| `index` | 3-bit code of the current window |
| `counts` | occurrences per code |

## Code

```cpp
        for (int i = 0; tosses[i] != '\0' && tosses[i + 1] != '\0' && tosses[i + 2] != '\0';
             ++i) {
```

```cpp
            int index = 0;
            if (tosses[i] == 'H') {
                index += 4;
            }
```

## Complexity

| phase | time | space |
|---|---|---|
| one dataset | O(length of the tosses) | O(1) |

| measure | Big O |
|---|---|
| time | one scan per dataset |
| space | eight counters |
