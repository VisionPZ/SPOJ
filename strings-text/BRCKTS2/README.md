# BRCKTS2 - Brackets (SPOJ)

<https://www.spoj.com/problems/BRCKTS2/>

## Problem

Each correct bracket sequence is drawn geometrically. `()` is a 1x1 square; wrapping a sequence in a pair surrounds its drawing with a rectangle two units wider and one unit taller than the highest point; concatenation places the drawings side by side, one unit apart. The bounded areas are painted alternately black and white, outermost black. Report the black area.

| item | bound |
|---|---|
| cases T | no stated bound |
| sequence length | less than 350000 |
| sequence | correct bracket sequence of `(` and `)` |

Sample:

```
2

((()))

(())(()(()))
```

Output:

```
10
20
```

## Idea

Every matched pair becomes one rectangle. A pair with `s` pairs below it is `2s-1` wide, because each child rectangle contributes its width plus one separating column, and its height is one more than its tallest child. A face between a rectangle and its children is the rectangle's area minus the children's areas, and faces alternate colour, so a pair at depth `d` contributes `(2s-1) * height` with sign `+` for even `d` and `-` for odd `d`.

## Why It Works

1. Widths add: `k` children of widths `w_i` occupy `sum(w_i) + k - 1` columns, and the surrounding pair adds one column on each side, so `w = 2s - 1` by induction.
2. Heights add: the surrounding rectangle is one unit taller than the tallest child, so `h = max(h_i) + 1` and a leaf is `1x1`.
3. The face inside a pair is exactly `w*h - sum(w_i*h_i)`, and it sits one wall deeper than the pair itself.
4. Summing `(-1)^depth * w*h` over all pairs telescopes the child terms away, leaving exactly the sum of the odd-depth faces, which are the black ones.
5. Each pair is pushed and popped once, so one left-to-right pass with a stack computes both `s` and `h`.

| term | meaning |
|---|---|
| `size` | pairs in the subtree of one rectangle |
| `height` | tallest rectangle inside, one for a leaf |
| `depth` | number of open rectangles around the pair |

## Code

```cpp
                int size = frame.size + 1;
                int height = frame.maxHeight + 1;
                long long area = (2LL * size - 1) * height;
```

```cpp
                if (frame.depth % 2 == 0) {
                    answer += area;
                } else {
                    answer -= area;
                }
```

```cpp
                    stack.back().size += size;
                    if (height > stack.back().maxHeight) {
                        stack.back().maxHeight = height;
                    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(length) | O(depth) |

| measure | Big O |
|---|---|
| time | linear in the input |
| space | O(n) for the stack |
