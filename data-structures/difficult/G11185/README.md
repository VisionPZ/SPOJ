# G11185 — Ordenación Grado 11 (SPOJ)
<https://www.spoj.com/problems/G11185/>

## Problem

One integer N is given. Build a vector of N cells, print it, then print a reordered version.

For a position i from 1 to N, an even i gives cell i times i plus one. An odd i gives three times i plus three.
Even-valued cells go first in descending order. Odd-valued cells follow in ascending order.

| Item | Value |
|---|---|
| Input | one integer N |
| Output | label SIN ORDENAR, the vector one value per line, label ORDENADO, the sorted vector one value per line |
| N bound | none stated; the harness tests up to 1000000 |
| Time limit | 1000 ms |
| Memory limit | 1536 MB |

The statement shows the example output as an image, so the contract text fixes the format used here.

The statement sample input follows verbatim.

```
10
```

The corresponding output follows the written contract.

```
SIN ORDENAR
6
5
12
17
18
37
24
65
30
101
ORDENADO
30
24
18
12
6
5
17
37
65
101
```

## Idea

Imagine splitting a deck into red and blue cards, stacking reds high to low and blues low to high.
The program fills cells by position parity, then splits them by value parity.
Each group gets its own comparison sort, and the two groups are joined.
Sorting the whole vector at once would mix the required orders and fail.

The joined groups form the requested vector.

## Why It Works

1. Position parity decides the formula, so filling cells needs one pass.
2. Value parity decides the destination group, so splitting is exact.
3. Descending order on even values fills the leading cells.
4. Ascending order on odd values fills the trailing cells.
5. The two groups are disjoint, so joining them loses no cell.

| Term | Meaning |
|---|---|
| cell | one vector value at a position |
| even group | cells whose value is even |
| odd group | cells whose value is odd |
| joined vector | even group followed by odd group |

The table captures the two-part ordering rule.

A script trace of the sample lists both groups.

```
cells: [6, 5, 12, 17, 18, 37, 24, 65, 30, 101]
even values descending: [30, 24, 18, 12, 6]
odd values ascending: [5, 17, 37, 65, 101]
```

Joining those lists reproduces the sample output.

## Code

**Vector construction and parity split.**
```cpp
  for (int index = 0; index < vectorSize; index++) {
    long long position = static_cast<long long>(index + 1);
    long long cell = (position & 1LL) == 0 ? (position * position + 1LL)
                                           : (3LL * (position + 1LL));
    originalVector[index] = cell;
    if ((cell & 1LL) == 0) {
      evenValues.push_back(cell);
    } else {
      oddValues.push_back(cell);
    }
  }
```

Positions start at one. Even positions use the square formula. Odd positions use the linear formula.

**Group sorting.**
```cpp
static bool descCmp(long long left, long long right) {
  return left > right;
}
```

```cpp
  std::sort(evenValues.begin(), evenValues.end(), descCmp);
  std::sort(oddValues.begin(), oddValues.end());
```

`descCmp` orders even values descending, and default `std::sort` orders odd values ascending.

**Vector writing.**
```cpp
static void writeVector(std::string &outputBuffer, const std::vector<long long> &values) {
  for (size_t i = 0; i < values.size(); i++) {
    appendLong(outputBuffer, values[i]);
  }
}
```

Each value ends its own line. The buffer flushes at its block size.

**Driver.**
```cpp
  std::string outputBuffer;
  outputBuffer.reserve(flushBlockBytes);
  appendBytes(outputBuffer, "SIN ORDENAR\n", 12);
  writeVector(outputBuffer, originalVector);
  appendBytes(outputBuffer, "ORDENADO\n", 9);
  writeVector(outputBuffer, evenValues);
  writeVector(outputBuffer, oddValues);
```

The driver prints the original vector, then prints the sorted even and odd groups. Labels match the statement wording.

## Complexity

Filling and sorting dominate the work.

| Phase | Time | Space |
|---|---|---|
| Input read | one pass over input bytes | input bytes |
| Vector fill | O(N) | N cells |
| Sorting | O(N log N) | two groups |
| Output | one write per block | buffer block |

Each cell is filled once and sorted once.

| Measure | Big O |
|---|---|
| Time | O(N log N) |
| Space | O(N) |

Checking every pair of cells would cost O(N squared), so comparison sorting wins.
