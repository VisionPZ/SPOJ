# FAKETSP - Fake TSP (SPOJ)

<https://www.spoj.com/problems/FAKETSP/>

## Problem

The salesman's route is already fixed, but each stop is only recorded in prose: a line such as `Then I traveled to (3.7, 5).` names a point `X` kilometers east and `Y` kilometers north of the origin. After every segment, print the total distance traveled so far.

| item | bound |
|---|---|
| records | a series of lines, terminated by EOF |
| coordinates | real numbers, possibly negative or written as `-.2` |
| distance | printed with exactly three decimals |

Sample:

```
I started out at (0, 5).
Then I traveled to (3.7, 5).
After a couple of drinks I wobbled to (2.7, 4).
The next morning I woke up near (4, 3).
I finished my journey in (-.2, 8).
```

Output:

```
The salesman has traveled a total of 3.700 kilometers.
The salesman has traveled a total of 5.114 kilometers.
The salesman has traveled a total of 6.754 kilometers.
The salesman has traveled a total of 13.284 kilometers.
```

## Idea

Scan each line for `(` and read the two numbers after it with `strtod`, accepting optional spaces around the comma and before `)`. Keep the previous point; for every new point add `sqrt(dx*dx + dy*dy)` to a running total and print the total. Lines without a valid pair are ignored, so ordinary prose parentheses cost nothing.

## Why It Works

1. Every stop is one parenthesized pair, so the pair (and nothing else on the line) determines the point.
2. The route is given in order; the distance traveled is exactly the sum of the segment lengths, so one pass with the previous point suffices.
3. `strtod` reads the longest numeric prefix and its end pointer tells whether the text really was a number, a comma and a closing parenthesis were found; otherwise the scan resumes after that `(`.
4. The cumulative sum is printed after each segment, which is precisely the requested running total.

| term | meaning |
|---|---|
| `previousX`, `previousY` | the last accepted point |
| `total` | distance accumulated over all completed segments |

## Code

**Reading one pair.** The scan retries after a `(` that does not hold a coordinate pair.

```cpp
      const char* open = std::strchr(cursor, '(');
      if (open == nullptr) break;
      char* end = nullptr;
      const double x = std::strtod(open + 1, &end);
      if (end == open + 1) {
        cursor = open + 1;
        continue;
      }
      const char* comma = end;
      while (*comma == ' ' || *comma == '\t') comma++;
      if (*comma != ',') {
        cursor = open + 1;
        continue;
      }
```

**Extending the tour.** Each accepted point closes one segment.

```cpp
      if (started) {
        const double deltaX = x - previousX;
        const double deltaY = y - previousY;
        total += std::sqrt(deltaX * deltaX + deltaY * deltaY);
        std::printf("The salesman has traveled a total of %.3f kilometers.\n", total);
      } else {
        started = true;
      }
```

**No hidden flush.** `getline` does not force the output buffer out on every input line.

```cpp
  std::cin.tie(nullptr);
```

## Complexity

| phase | time | space |
|---|---|---|
| one line | O(line length) | O(line length) |
| whole input | O(total input size) | O(longest line) |

| measure | Big O |
|---|---|
| time | linear in the input |
| space | O(longest line) |
