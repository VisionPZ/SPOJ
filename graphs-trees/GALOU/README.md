# GALOU - Galou is back! (SPOJ)

<https://www.spoj.com/problems/GALOU/>

## Problem

A tractor engine is an R x C parallelogram grid of gear positions, given in the input as a rectangle with each row left aligned. Each position holds at most one gear: `.` none, `*` a gear that is not initially activated, `I` a gear that is initially activated and tries to turn clockwise. A gear meshes with up to six adjacent gears; a gear trying to turn forces every neighbor to try turning the opposite way. After the engine starts, each gear is turning clockwise `(`, turning counter-clockwise `)`, free `F` (nothing is trying to turn it), or blocked `B` (it is trying to turn both ways at once). The input ends with `0 0`; for each case output an empty line followed by R lines of C characters.

| item | bound |
|---|---|
| rows R | 1 to 100 |
| columns C | 1 to 100 |
| gears per position | at most one |
| cases | until `0 0` |

The six neighbors of cell `(r, c)`:

```
(r-1, c)  (r-1, c+1)  (r, c-1)  (r, c+1)  (r+1, c-1)  (r+1, c)
```

Sample:

```
4 3
...
.*.
.I.
...
4 4
....
.**.
.I..
..*.
0 0
```

Output:

```

...
.).
.(.
...

....
.BB.
.B..
..F.
```

## Idea

Every mesh edge flips the turning direction, so inside one connected component of gears the direction alternates in two parity classes. Once one gear of the component has a direction, every other gear is forced. A component that contains no initial gear never turns, so all its gears are free. A component whose constraints contradict each other is entirely blocked: an edge joining two gears of the same parity is an odd cycle, and two initial gears in different parity classes disagree with their own clockwise start. A blocked gear tries both ways, so it forces both ways onto its neighbors and the block spreads through the whole component. Otherwise each gear is clockwise exactly when its parity equals the parity of the component's initial gear.

## Why It Works

1. Along every edge the direction flips, so a gear at even distance from an initial gear turns clockwise and one at odd distance turns counter-clockwise.
2. Two paths of different parity to the same gear impose both directions on it; a gear with both directions is blocked and passes both directions to every neighbor, so any contradiction blocks the entire connected component.
3. An edge whose endpoints share a parity closes an odd cycle; two initial gears reached with different parities contradict the fact that both start clockwise.
4. Without a contradiction each gear receives exactly one direction, and a component with no initial gear receives none, which is the definition of free.

| term | meaning |
|---|---|
| `parity` | distance class mod 2 inside a component |
| `initialParity` | parity of the first `I` gear of the component |
| `blocked` | component has a parity contradiction |

## Code

The six mesh offsets:

```cpp
    const int dr[6] = {-1, -1, 0, 0, 1, 1};
    const int dc[6] = {0, 1, -1, 1, -1, 0};
```

Parity propagation with odd-cycle detection:

```cpp
            if (parity[nr][nc] == -1) {
              parity[nr][nc] = parity[r][c] ^ 1;
              comp[nr][nc] = id;
              pending.push_back(std::make_pair(nr, nc));
            } else if (parity[nr][nc] == parity[r][c]) {
              blocked[id] = 1;
            }
```

Initial gears anchor the direction and detect disagreement:

```cpp
          if (grid[r][c] == 'I') {
            if (initialParity[id] == -1) {
              initialParity[id] = parity[r][c];
            } else if (initialParity[id] != parity[r][c]) {
              blocked[id] = 1;
            }
          }
```

State selection:

```cpp
        if (initialParity[id] == -1) {
          std::putchar('F');
        } else if (blocked[id]) {
          std::putchar('B');
        } else {
          std::putchar(parity[r][c] == initialParity[id] ? '(' : ')');
        }
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(R * C) | O(R * C) |

| measure | Big O |
|---|---|
| time | linear in the grid size |
| space | two R x C integer grids plus per-component flags |
