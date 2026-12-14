# NABILHACKER - Hacking the Password (SPOJ)

<https://www.spoj.com/problems/NABILHACKER/>

## Problem

A keylogger records every key typed while a password is entered, including the cursor keys and backspace. Given T recorded strings, replay each one and print the password that ends up on screen.

| key | meaning |
|---|---|
| `<` | left arrow: move the cursor one position left |
| `>` | right arrow: move the cursor one position right |
| `-` | backspace: delete the character left of the cursor |
| anything else | insert that character at the cursor |

| item | bound |
|---|---|
| cases T | first line of the input |
| string length | 1 to 1000000 |
| alphabet | upper/lowercase letters, digits, `<`, `>`, `-` |
| time limit | 2 s |
| source limit | 50000 B |
| memory limit | 1536 MB |

Sample input:

```
2
<<BP<A>>Cd-
ThisIsS3Cr3t
```

Sample output:

```
BAPC
ThisIsS3Cr3t
```

## Idea

Keep the text split at the cursor into two stacks. `leftBuf` holds the characters before the cursor and `rightBuf` holds the characters after it, stored in reverse so the nearest character is on top. Inserting pushes onto the left stack, `<` moves the top of the left stack to the right stack, `>` moves it back, and `-` pops the left stack. At the end the password is the left stack followed by the right stack drained in order.

## Why It Works

1. The invariant is that `leftBuf[0..leftCount)` concatenated with the reverse of `rightBuf[0..rightCount)` is always the current screen text, with the cursor between the two parts.
2. Every key only moves one character between the two stacks or pushes/pops the left one, which is exactly what the cursor and backspace do, so the invariant is preserved.
3. A `<` at the start, a `>` at the end and a `-` on an empty left stack change nothing, matching the cursor stopping at the screen edges.
4. When the input ends the cursor position is irrelevant, and draining the right stack from the top down restores the text after the cursor in correct order.

| term | meaning |
|---|---|
| `leftCount` | characters before the cursor |
| `rightCount` | characters after the cursor, stored reversed |

## Code

```cpp
            if (key == '<') {
                if (leftCount > 0) {
                    rightBuf[rightCount++] = leftBuf[--leftCount];
                }
            } else if (key == '>') {
                if (rightCount > 0) {
                    leftBuf[leftCount++] = rightBuf[--rightCount];
                }
            } else if (key == '-') {
                if (leftCount > 0) {
                    --leftCount;
                }
            } else {
                leftBuf[leftCount++] = key;
            }
```

```cpp
        fwrite(leftBuf, 1, static_cast<size_t>(leftCount), stdout);
        while (rightCount > 0) {
            putchar(rightBuf[--rightCount]);
        }
        putchar('\n');
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(\|s\|) | O(\|s\|) |
| whole input | O(sum of \|s\|) | O(max \|s\|) |

| measure | Big O |
|---|---|
| time | linear in the input |
| space | linear in the longest string |
