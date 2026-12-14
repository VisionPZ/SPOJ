# BOI7SOU - Sound (SPOJ)

<https://www.spoj.com/problems/BOI7SOU/>

## Problem

A recording is n samples long. A stretch of m samples counts as silence when its highest and lowest values differ by at most c. Report every 1-based position where such a stretch starts, one per line, or `NONE`.

The first line holds n, m and c. The second line holds the n samples.

| item | bound |
|---|---|
| samples n | 1 to 1000000 |
| window m | 1 to 10000 |
| noise c | 0 to 10000 |
| sample value | 0 to 1000000 |
| time / memory | 1 s / 1536 MB |

Sample:

```
7 2 0
0 1 1 2 3 2 2
```

Output:

```
2
6
```

## Idea

Slide a window of m samples across the recording and track its smallest and largest value. Two monotonic deques do the tracking: the minimum deque keeps values rising from front to back, the maximum deque keeps them falling. Each sample enters and leaves each deque once, so the whole scan is linear.

## Why It Works

1. The front of the minimum deque is the smallest value in the current window; the front of the maximum deque is the largest.
2. A new sample pops every smaller tail from the minimum deque, because those values can never be the minimum of this or any later window.
3. The same eviction on the maximum deque removes every larger tail.
4. Indices older than the window start are dropped from the front, so both fronts always belong to the current window.
5. The window is silence exactly when the two fronts differ by at most c.

| term | meaning |
|---|---|
| `minimumWindow` | deque of samples with increasing values |
| `maximumWindow` | deque of samples with decreasing values |
| `windowStart` | 0-based first index of the current window |

For the sample, the window diffs are 1, 0, 1, 1, 1, 0, so the starts 2 and 6 are reported.

## Code

Read the whole input once, then scan digits with a hand parser.

```cpp
    std::size_t scanPosition = 0;
    auto nextInt = [&](int &result) -> bool {
        while (scanPosition < inputData.size() &&
               (inputData[scanPosition] < '0' || inputData[scanPosition] > '9')) {
            ++scanPosition;
        }
```

Keep the minimum deque monotonic.

```cpp
        while (!minimumWindow.empty() && minimumWindow.back().value >= value) {
            minimumWindow.pop_back();
        }
        minimumWindow.push_back({position, value});
```

Accept the window when its extremes are close enough and buffer the line.

```cpp
        if (maximumWindow.front().value - minimumWindow.front().value <= noiseLimit) {
            foundSilence = true;
            char digits[16];
            std::to_chars_result converted =
                std::to_chars(digits, digits + sizeof(digits), windowStart + 1);
```

## Complexity

| phase | time | space |
|---|---|---|
| scan | O(n) | O(m) deques |
| output | O(k) lines | O(1) block |

| measure | Big O |
|---|---|
| time | O(n + k), k = reported starts |
| space | O(m) |

The naive check rescans every window, O(n m), which is too slow for a million samples.
