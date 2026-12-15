# BRCKTCHK - Bracket Check (SPOJ)

<https://www.spoj.com/problems/BRCKTCHK/>

## Problem

A string built from the eight bracket characters `( ) [ ] { } < >` is valid when every closing bracket closes the most recent unmatched opening bracket of its own type. Print `Yes` for a valid string and `No` otherwise.

| item | bound |
|---|---|
| length | 1 to 100000 |
| alphabet | `()[]{}<>` |

Sample:

```
([]{})
```

Output:

```
Yes
```

The second sample `([<]{>})` prints `No`.

## Idea

Keep a stack of opening brackets that still wait for their partner. An opening bracket is pushed. A closing bracket must match the stack top, and the string is valid exactly when the stack is empty after the last character.

## Why It Works

1. A closing bracket can only be matched by an opening bracket pushed after all still unmatched openers, which is exactly the stack top.
2. A mismatch or an empty stack at a closing bracket proves the string invalid, with that position as witness.
3. If the scan ends with an empty stack, every pair was removed in correct nested order; otherwise the leftovers are unclosed openers.
4. One left-to-right pass decides the balanced-bracket language, so the check is linear.

## Code

```cpp
static char stack[100005];

static bool valid(const char* text) {
  int top = 0;
  for (int index = 0; text[index] != '\0'; index++) {
    char symbol = text[index];
    if (symbol == '(' || symbol == '[' || symbol == '{' || symbol == '<') {
      stack[top++] = symbol;
      continue;
    }
```

```cpp
    if (top == 0 || stack[top - 1] != wanted) return false;
    top--;
  }
  return top == 0;
}
```

```cpp
int main() {
  char text[100005];
  while (std::scanf("%100004s", text) == 1) {
    std::printf("%s\n", valid(text) ? "Yes" : "No");
  }
  return 0;
}
```

## Complexity

| phase | time | space |
|---|---|---|
| one string | O(n) | O(n) |

| measure | Big O |
|---|---|
| time | linear in the string length |
| space | O(n) for the stack |
