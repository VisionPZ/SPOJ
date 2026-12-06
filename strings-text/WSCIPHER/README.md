# WSCIPHER — Ws Cipher (SPOJ)

https://www.spoj.com/problems/WSCIPHER

## Problem

Decrypt a message that was encrypted by independently rotating three letter groups left by fixed amounts. The message contains only lowercase letters and underscores. The three groups are [a-i], [j-r], and [s-z with underscore]. Each group is rotated left by its own key k1, k2, or k3. Decryption means rotating each group right by the same key. The input gives one or more cases, each with a line of three keys followed by a line of encrypted text. The keys are positive integers from 1 to 100. The text is at most 80 characters. Input ends when all three keys are 0. Output one decrypted line per case.

| Item | Value |
|------|-------|
| Input | Keys k1 k2 k3 on one line, then encrypted message on next line |
| Output | Decrypted message per input case |
| String length | 1..80 |
| Key range | 1..100 |
| Time limit | 1 s |
| Memory limit | 1536 MB |

**Sample input:**
```
2 3 1
_icuo_bfnwhoq_kxert
1 1 1
bcalmkyzx
3 7 4
wcb_mxfep_dorul_eov_qtkrhe_ozany_dgtoh_u_eji
2 4 3
cjvdksaltbmu
0 0 0
```

**Sample output:**
```
the_quick_brown_fox
abcklmxyz
the_quick_brown_fox_jumped_over_the_lazy_dog
ajsbktcludmv
```

## Idea

Each group of letters is an independent circle. Pick the letters belonging to one group, list them in the order they appear, and shift them right by the key. The other groups stay put. Do this for all three groups on the same string and you get the original message.

The algorithm scans the encrypted string once. For each character, it walks forward through the string counting only characters from the same group. When it has counted the key value, it places the character there. The walk wraps around the end of the string. Walking forward by k within the same group is a right rotation by k.

A naive implementation that builds position lists per group would use extra memory. The walk-forward approach needs no extra arrays beyond one output buffer.

## Why It Works

1. Encryption rotates each group left by k. Decryption reverses this by rotating right by k.
2. Walking forward by k same-group characters from a character's current position finds where that character should go after a right rotation by k.
3. The three groups are independent. Rotating one group does not change the other groups.
4. The walk wraps around the string because rotation is circular.
5. Each character from the encrypted string lands at exactly one position in the decrypted string.

**Example.** Keys k1=2, k2=3, k3=1.

Encrypted: `_icuo_bfnwhoq_kxert`
Group [a-i] at positions {1,2,6,7,10,17} has letters {i,c,b,f,h,e}.

Character 'i' is at position 1. Walk forward through same-group letters: position 2 has 'c' (count 1), position 6 has 'b' (count 2). Place 'i' at position 6. 'i' goes back to where it was in the original message `the_quick_brown_fox`.

Continuing this for every character rebuilds the original text.

## Code

```cpp
#include <cstdio>
#include <cstring>

int main()
{
```
Main loop. Read three keys. Stop when all are zero.

```cpp
    for (;;)
    {
        int k1, k2, k3;

        if (scanf("%d %d %d", &k1, &k2, &k3) != 3)
            break;
        if (k1 == 0 && k2 == 0 && k3 == 0)
            break;

        char s[100];
        if (scanf("%s", s) != 1)
            break;
        int N = (int)strlen(s);
        char out[100];
        out[N] = 0;
```
Read the encrypted message. Allocate an output buffer of the same length.

```cpp
        for (int pos = 0; pos < N; pos++)
        {
            char ch = s[pos];
            int groupKey;
            if (ch >= 'a' && ch <= 'i')
                groupKey = k1;
            else if (ch >= 'j' && ch <= 'r')
                groupKey = k2;
            else
                groupKey = k3;
```
Assign the right key based on which group the character belongs to.

```cpp
            int nextPos = pos;
            int count = 0;
            while (count < groupKey)
            {
                nextPos = (nextPos + 1) % N;
                char nc = s[nextPos];
                int sameGroup = 0;
                if (ch >= 'a' && ch <= 'i')
                {
                    if (nc >= 'a' && nc <= 'i')
                        sameGroup = 1;
                }
                else if (ch >= 'j' && ch <= 'r')
                {
                    if (nc >= 'j' && nc <= 'r')
                        sameGroup = 1;
                }
                else
                {
                    if ((nc >= 's' && nc <= 'z') || nc == '_')
                        sameGroup = 1;
                }
                if (sameGroup)
                    count++;
            }
            out[nextPos] = ch;
```
Walk forward, wrapping at the string end. Count only characters in the same group as the current character. When the count reaches the key, place the character at that position. This is a right rotation by k within the group.

```cpp
        }

        printf("%s\n", out);
    }

    return 0;
}
```
Print the decrypted line with a trailing newline. Repeat until the sentinel line.

## Complexity

| Phase | Time | Space |
|-------|------|-------|
| Per character scan and walk | O(N * k) worst-case, O(N) with N ≤ 80 and k ≤ 100 | O(N) |
| Output | O(N) | O(N) |
| Total per case | O(N * k) | O(N) |

**Time:** Each character walks forward through at most k same-group characters. With N ≤ 80 and k ≤ 100, the walk never exceeds a few hundred steps per character. The total per case is at most a few thousand steps.

**Space:** One output buffer of size N for each case, reused. No extra arrays per group.

**Naive alternative:** Building position lists per group and rotating them would also work in O(N), but the walk-forward approach is simpler and needs no extra storage. For N ≤ 80 the cost difference is invisible.