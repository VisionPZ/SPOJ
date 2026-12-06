# GEOM — Geometry and a Square (SPOJ)

<https://www.spoj.com/problems/GEOM/>

## Problem

An axis-aligned square is given by the point where its diagonals meet and by the length of its side. A point `P` outside the four vertices is also given. Through each vertex a line is drawn perpendicular to the segment from the next vertex to `P`. The task is to decide whether the four lines meet in one point and, if they do, print that point.

Input: repeated cases until end of file. Each case has three lines: the center coordinates, the side length, and the coordinates of `P`.

Output: `YES` and the intersection point rounded to one decimal, or `NO`.

| Quantity | Bound |
|---|---|
| Absolute coordinate value | at most 100 |
| Side length | integer |
| Time limit | 1000 ms |
| Memory limit | 1536 MB |

Sample input:

```text
10 10
20
5 12
```

Sample output:

```text
YES
8.0 5.0
```

## Idea

The four lines always meet, and the meeting point is `P` rotated a quarter turn about the square's center.

Take the square with corners `A(-1,1)`, `B(1,1)`, `C(1,-1)`, `D(-1,-1)` and write `P = (p,q)`. The line through `A` perpendicular to `BP` has equation `(p-1)(x+1) + (q-1)(y-1) = 0`. The line through `B` perpendicular to `CP` gives `(p-1)(x-1) + (q+1)(y-1) = 0`. Subtracting them forces `y = p`, and then `x = -q`. The point `(-q,p)` also satisfies the other two line equations. Scaling and translating the square moves this point to the rotation of `P`.

The program therefore computes `(centerX - (pointY - centerY), centerY + (pointX - centerX))` for each case. The naive way solves four line equations numerically, which adds rounding work for a result that is an integer.

## Why It Works

1. A square is symmetric under a quarter turn about its center.
2. The four perpendicular directions rotate with the vertices, so the four lines are the rotated copies of one another.
3. The rotation of `P` by a quarter turn lies on the first line by construction, and the same rotation argument puts it on the other three.
4. With integer center and integer `P`, the rotated coordinates are integers, so one decimal place is exact.

| Symbol | Meaning |
|---|---|
| `centerX`, `centerY` | intersection of the square's diagonals |
| `pointX`, `pointY` | coordinates of `P` |
| `answerX`, `answerY` | coordinates of the common point |

For the sample, the center is `(10,10)` and `P` is `(5,12)`. The rotation gives `(10 - (12 - 10), 10 + (5 - 10)) = (8,5)`, printed as `8.0 5.0`.

## Code

The main loop reads one case, applies the rotation, and writes the answer.

```cpp
    while (nextInteger(centerX) && nextInteger(centerY) && nextInteger(sideLength) &&
           nextInteger(pointX) && nextInteger(pointY)) {
        long long answerX = centerX - (pointY - centerY);
        long long answerY = centerY + (pointX - centerX);
        writeByte('Y');
        writeByte('E');
        writeByte('S');
        writeByte('\n');
        writeDecimal(answerX);
        writeByte(' ');
        writeDecimal(answerY);
        writeByte('\n');
    }
```

The decimal writer always prints a `.0` suffix because the result is an integer.

```cpp
void writeDecimal(long long value) {
    writeInteger(value);
    writeByte('.');
    writeByte('0');
}
```

The scanner reads every non-digit as a separator and keeps the sign branch for completeness.

```cpp
bool nextInteger(long long &value) {
    int current = nextByte();
    while (current != -1 && (current < '0' || current > '9') && current != '-') {
        current = nextByte();
    }
    if (current == -1) {
        return false;
    }
    int sign = 1;
    if (current == '-') {
        sign = -1;
        current = nextByte();
    }
    long long result = 0;
    while (current >= '0' && current <= '9') {
        result = result * 10 + (current - '0');
        current = nextByte();
    }
    value = sign * result;
    return true;
}
```

## Complexity

| Phase | Time | Space |
|---|---|---|
| One case | `O(1)` | `O(1)` |
| `k` cases | `O(k)` | `O(1)` |

Total time is `O(k)` and total space is `O(1)`. A numerical line solver costs more per case and introduces floating-point rounding.
