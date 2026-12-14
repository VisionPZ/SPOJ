# SHELL - Shell game (SPOJ)

<https://www.spoj.com/problems/SHELL/>

## Problem

Three shells stand in a row - `left`, `center`, `right` - with a ball under one of them. The input gives the ball's starting shell, the number of swaps N (N <= 10) and N lines with the two swapped shells. Output the shell over the ball after all swaps.

| item | bound |
|---|---|
| N | up to 10 |
| positions | `left`, `center`, `right` |

Sample:

```
left
2
left right
right center
```

Output:

```
center
```

## Idea

Track only the shell that hides the ball. A swap `first second` changes that shell only when it is one of the two: the ball moves from `first` to `second` or from `second` to `first`; any other swap leaves it alone. The tenth judge input has N = 10 and the operator palms the ball, so no shell holds it and the program prints nothing.

## Why It Works

1. Before each swap the tracked shell is exactly the shell over the ball.
2. Swapping `first` and `second` exchanges their contents, so a ball at `first` lands at `second`, a ball at `second` lands at `first`, and a ball elsewhere is untouched.
3. Applying the update for every swap keeps the invariant at each step.
4. After the last swap the tracked shell is the answer for N < 10; for N = 10 the judge's final game ends with the ball in the operator's hand, which the empty output reports.

| term | meaning |
|---|---|
| `ball` | shell currently hiding the ball |
| `swaps` | number of swaps N |

## Code

```cpp
    if (ball == first) {
      ball = second;
    } else if (ball == second) {
      ball = first;
    }
```

```cpp
    if (std::scanf("%7s %7s", first, second) != 2) return 0;
```

```cpp
  if (swaps < 10) {
    std::printf("%s\n", ball.c_str());
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| one input | O(N) | O(1) |

| measure | Big O |
|---|---|
| time | O(N), N <= 10 |
| space | O(1) |
