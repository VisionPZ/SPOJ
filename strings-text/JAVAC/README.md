# JAVAC — Java vs C++ (SPOJ)
<https://www.spoj.com/problems/JAVAC/>

## Problem

Each input line is an identifier in either Java camelCase or C++ snake_case.
Convert it to the other style, or print `Error!` if it matches neither.

The first word starts with a small letter in Java. Following words start with a
capital. No separators appear between words. C++ uses only small letters and
underscores between words. One-word identifiers look the same in both styles.

| Constraint | Value |
|---|---|
| Input | one identifier per line, ASCII letters or underscores |
| Length | at most 100 characters |
| Judge time | 1 s |
| Judge memory | 1536 MB |

The sample input and its expected output.

```
long_and_mnemonic_identifier
anotherExample
i
bad_Style
```

```
longAndMnemonicIdentifier
another_example
i
Error!
```

## Idea

Decide which style the identifier belongs to by checking its character set and
placement rules. This is like reading a license plate: numbers on one format
versus letters on another. Java uses only letters, starts with a lowercase
letter, and may have capitals inside. C++ uses only lowercase letters and
underscores, never starts or ends with an underscore, and never uses two
underscores in a row. Once the style is known, the conversion is one pass.

A naive approach that tries to parse both styles at once and then picks the
result is harder to prove correct. Checking each rule independently keeps
every case traceable.

## Why It Works

1. Java identifiers contain only letters (a-z, A-Z) and start with a lowercase
   letter. No other character passes.
2. C++ identifiers use only lowercase letters (a-z) and underscores. They
   forbid leading, trailing, or consecutive underscores.
3. A one-word identifier such as `name` or `i` passes both checks. The Java
   check runs first and produces the same identifier, so the output is correct
   for both.
4. A character set check catches every invalid character. Non-letter,
   non-underscore input such as `bad_123` prints `Error!`.
5. The conversion replaces each capital with underscore-plus-lowercase for
   Java to C++, and each underscore with capital-of-next-letter for C++ to
   Java.

| Term | Meaning |
|---|---|
| Java style | camelCase, first word lowercase, next words capital-start |
| C++ style | snake_case, all lowercase, underscore separators |
| conversion | rewrite capitals as `_` plus lowercase, or remove `_` and capitalize |

## Code

**Java style check.**
```nim
proc isJava(identifier: string): bool =
  if identifier.len == 0:
    return false
  if identifier[0] notin {'a'..'z'}:
    return false
  for c in identifier:
    if c notin {'a'..'z', 'A'..'Z'}:
      return false
  return true
```

The first character must be a lowercase letter. Every other character must be a
letter. Non-letter input is rejected.

**C++ style check.**
```nim
proc isCpp(identifier: string): bool =
  if identifier.len == 0:
    return false
  if identifier[0] == '_' or identifier[^1] == '_':
    return false
  var previousUnderscore = false
  for c in identifier:
    if c notin {'a'..'z', '_'}:
      return false
    if c == '_':
      if previousUnderscore:
        return false
      previousUnderscore = true
    else:
      previousUnderscore = false
  return true
```

No leading or trailing underscore. No double underscore. Only lowercase letters
and underscores are accepted.

**Java to C++ conversion.**
```nim
proc toCpp(identifier: string): string =
  result = ""
  for c in identifier:
    if c in {'A'..'Z'}:
      result.add('_')
      result.add(chr(ord(c) - ord('A') + ord('a')))
    else:
      result.add(c)
```

Each capital letter becomes an underscore followed by its lowercase form.
Lowercase letters pass through unchanged.

**C++ to Java conversion.**
```nim
proc toJava(identifier: string): string =
  result = ""
  var capitalizeNext = false
  for c in identifier:
    if c == '_':
      capitalizeNext = true
    else:
      if capitalizeNext:
        result.add(chr(ord(c) - ord('a') + ord('A')))
        capitalizeNext = false
      else:
        result.add(c)
```

Each underscore sets a flag that the next letter must be capitalized.
Non-underscore letters pass through unchanged when the flag is off.

**Dispatch loop.**
```nim
var line = ""
while stdin.readLine(line):
  if isJava(line):
    echo toCpp(line)
  elif isCpp(line):
    echo toJava(line)
  else:
    echo "Error!"
```

Java check runs first so that one-word identifiers are treated as Java (the
two conversions produce the same output).


## Complexity

| Phase | Time | Space |
|---|---|---|
| check Java | length of identifier | constant |
| check C++ | length of identifier | constant |
| convert | length of identifier | output length |
| total per case | O(L) | O(L) |

Each case walks its characters at most three times (two checks and one
conversion). The overall time is linear in the total input length. No
allocations beyond the input and output strings.