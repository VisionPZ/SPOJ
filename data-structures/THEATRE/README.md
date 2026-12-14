# THEATRE - Movie Theatre Madness (SPOJ)

<https://www.spoj.com/problems/THEATRE/>

## Problem

Friends sit in one column, back to front, with distinct heights. For every friend, find the closest person in front who is taller, or use height 1 when nobody blocks the view. Print the product of those heights modulo 1000000007.

| item | bound |
|---|---|
| friends N | 2 to 100000 |
| each height | 1 to 1000000000 |
| heights | pairwise distinct |

Sample:

```
5
5 2 1 4 3
```

Output:

```
16
```

## Idea

Scan from the front of the column to the back while keeping a monotonic decreasing stack of heights. For the current friend, everything on the stack that is not taller is useless: it is both shorter and farther away than the current friend for anyone behind. After popping those entries, the stack top is exactly the closest taller person in front, and the current height is pushed as a new candidate.

## Why It Works

1. The stack always holds a decreasing sequence of heights ordered by seat, so its top is the nearest surviving candidate.
2. Any entry with height at most the current height cannot block the current friend, and it also cannot block anyone farther back, since the current friend is nearer and at least as tall; popping it is safe.
3. After the pops, the top is taller than the current height and no closer taller seat exists, because closer seats were either popped as too short or are still above it.
4. An empty stack means no taller person is in front, so the factor is 1.
5. Every seat is pushed once and popped at most once, and the running product is reduced modulo 1000000007 after each factor.

| term | meaning |
|---|---|
| `heights` | seat heights from back to front |
| `stack` | decreasing candidate heights, nearest on top |
| `blocker` | closest taller height, or 1 |
| `product` | running product modulo 1000000007 |

For the sample the factors are 1, 4, 4, 1, 1, and their product is 16.

## Code

The input is read with checked `scanf` calls:

```cpp
  int count;
  if (std::scanf("%d", &count) != 1) return 0;
  std::vector<int> heights(static_cast<std::size_t>(count));
  for (auto& height : heights) {
    if (std::scanf("%d", &height) != 1) return 0;
  }
```

The reverse sweep pops every candidate that cannot block, then takes the top:

```cpp
  for (std::size_t index = heights.size(); index-- > 0;) {
    const int height = heights[index];
    while (!stack.empty() && stack.back() <= height) stack.pop_back();
    const long long blocker = stack.empty() ? 1 : stack.back();
    product = product * blocker % modulus;
    stack.push_back(height);
  }
```

The 64-bit product keeps the multiplication below `10^18` before the modulus is applied.

## Complexity

| phase | time | space |
|---|---|---|
| read | O(N) | O(N) heights |
| sweep | O(N) pushes and pops | O(N) stack |
| write | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | O(N) |
| space | O(N) |
