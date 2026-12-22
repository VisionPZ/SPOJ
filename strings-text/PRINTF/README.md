# PRINTF — Printf Parser (SPOJ)

https://www.spoj.com/problems/PRINTF/

## Problem

Each test line contains one valid C `printf` statement with at least one format specifier.
The program prints the exact text that statement would produce when executed.

The first line holds a positive integer `T`.
Each of the next `T` lines holds `printf("A",A1,A2,...);`, where `A` mixes lowercase letters, spaces, and specifiers `%d`, `%c`, `%f`, or `%s`.

Arguments match the specifiers in count, order, and type.
Print one output line per statement, with `%f` formatted to six digits after the decimal point.

The table below lists the problem limits.

| Item | Value |
| --- | --- |
| Test cases (`T`) | Positive integer (unbounded in statement) |
| Statement length | Fewer than 500 characters |
| Format specifiers | `%d`, `%c`, `%f`, `%s` |
| Time limit | 1000 ms |
| Memory limit | 1536 MB |
| Source limit | 50000 B |

The statement scores by source length, and our implementation stays well inside the byte cap.

Sample input:

```text
2
printf("%c %d%f",'L',123,4.5);
printf("hello %f world %d nice %f computer %c is easy %s",2.34123245231,100,1.41414141,'S',"problem");
```

Sample output:

```text
L 1234.500000
hello 2.341232 world 100 nice 1.414141 computer S is easy problem
```

## Idea

Think of reading a form letter with blanks while keeping a second finger on the answer list.
This program uses a single-pass two-cursor scanner (one index walks the format string while another index walks the arguments).
It reads input in 256 KiB chunks, emits literal text straight into a 256 KiB output buffer, and converts each argument once in linear time.

A naive parser that splits on commas breaks whenever a string or character literal holds a comma, and it allocates extra copies for every token.
Two cursors avoid both bugs and keep memory tiny.

## Why It Works

1. The opening quote `"` starts the format string, and the next `"` ends it because `A` holds no quotes.
2. Every character inside `A` that is not `%` copies directly to the output buffer.
3. Each specifier moves `argPos` past separating commas and whitespace to the start of the next matching literal.
4. Parsing `%c` between single quotes and `%s` between double quotes keeps commas, `%d`, and punctuation inside arguments literal.
5. Integer scanning strips optional signs and leading zeros, emitting `0` when all digits are zero so `-0` never prints a stray minus sign.
6. Float conversion uses `std::strtod` and `std::sprintf` with `"%.6f"`, matching C rounding to six decimal places.

The table below lists each specifier and its conversion rule.

| Specifier | Argument syntax | Output rule |
| --- | --- | --- |
| `%d` | Optional `+`/`-` and digits | Normalized base-10 integer (`-0` becomes `0`) |
| `%c` | Single-quoted character | Single character (handles escape sequences) |
| `%f` | Floating-point literal | Rounded to six decimal digits via `%.6f` |
| `%s` | Double-quoted string | Raw characters until closing quote |
| `%%` | None | Literal `%` without consuming an argument |

Each rule consumes the exact bytes of its own argument and leaves `argPos` ready for the next specifier.

Worked example on `printf("%c %d%f",'L',123,4.5);` (length 30):

- `formatStart = 7`, `formatEnd = 15`, so `format = "%c %d%f"` and `argPos` starts at `16` (`",'L',123,4.5);"`).
- `%c` skips `,`, reads `'L'`, emits `L`, and advances past `'`.
- Literal `' '` emits a space.
- `%d` skips `,`, reads `123`, and emits `123`.
- `%f` skips `,`, parses `4.5` as `double`, and emits `4.500000`.
- End of format string emits `\n`, giving `L 1234.500000`.

Note: `readNextStatement` ignores `\r` bytes and blank lines between statements, so CRLF line endings and missing trailing newlines parse cleanly.

## Code

Chunked I/O buffers stdin and stdout in 256 KiB blocks to minimize system calls.

```cpp
static const std::size_t ioBufferBytes = 1u << 18;
static char inputBuffer[ioBufferBytes];
static std::size_t inputPos = 0;
static std::size_t inputEnd = 0;
static char outputBuffer[ioBufferBytes];
static std::size_t outputPos = 0;

static int readByte() {
    if (inputPos >= inputEnd) {
        inputEnd = std::fread(inputBuffer, 1, ioBufferBytes, stdin);
        inputPos = 0;
        if (inputEnd == 0) {
            return EOF;
        }
    }
    return static_cast<unsigned char>(inputBuffer[inputPos++]);
}
```

It returns `EOF` when `fread` yields zero bytes, and casts characters to `unsigned char` before widening to `int`.
The block runs in `O(1)` amortized time per byte.

Integer formatting trims signs and leading zeros without fixed-width overflow.

```cpp
static void appendFormattedInt(const std::string& line, std::size_t& argPos) {
    advanceToArgValue(line, argPos);
    bool isNegative = false;
    if (argPos < line.size() && line[argPos] == '-') {
        isNegative = true;
        ++argPos;
    } else if (argPos < line.size() && line[argPos] == '+') {
        ++argPos;
    }
    std::size_t digitsStart = argPos;
    while (argPos < line.size() && line[argPos] >= '0' && line[argPos] <= '9') {
        ++argPos;
    }
    std::size_t digitsEnd = argPos;
    std::size_t firstNonZero = digitsStart;
    while (firstNonZero < digitsEnd && line[firstNonZero] == '0') {
        ++firstNonZero;
    }
    if (firstNonZero == digitsEnd) {
        appendChar('0');
    } else {
        if (isNegative) {
            appendChar('-');
        }
        appendBytes(line.data() + firstNonZero, digitsEnd - firstNonZero);
    }
}
```

Comparing `firstNonZero == digitsEnd` collapses `0`, `+0`, `-0`, and `000` into `0`.
Each digit is scanned once and copied once, costing `O(digits)`.

Float formatting delegates rounding to the C standard library inside a 512-byte stack buffer.

```cpp
static void appendFormattedFloat(const std::string& line, std::size_t& argPos, std::string& floatToken) {
    advanceToArgValue(line, argPos);
    floatToken.clear();
    while (argPos < line.size()) {
        char ch = line[argPos];
        if (ch == ',' || ch == ')' || ch == ';' || ch == ' ' || ch == '\t' || ch == '\r') {
            break;
        }
        floatToken.push_back(ch);
        ++argPos;
    }
    double floatValue = std::strtod(floatToken.c_str(), 0);
    char numberBuffer[512];
    int written = std::sprintf(numberBuffer, "%.6f", floatValue);
    if (written > 0) {
        appendBytes(numberBuffer, static_cast<std::size_t>(written));
    }
}
```

Stopping at `,`, `)`, `;`, or whitespace isolates the numeric token, and 512 bytes fits the largest finite `double` under `%.6f`.
Reusing `floatToken` avoids heap churn across lines.

The statement driver walks both cursors left to right across one line.

```cpp
static void processStatement(const std::string& line, std::string& floatToken) {
    std::size_t formatStart = line.find('"');
    if (formatStart == std::string::npos) {
        return;
    }
    std::size_t formatEnd = line.find('"', formatStart + 1);
    if (formatEnd == std::string::npos) {
        return;
    }
    std::size_t argPos = formatEnd + 1;
    for (std::size_t formatPos = formatStart + 1; formatPos < formatEnd; ++formatPos) {
        char ch = line[formatPos];
        if (ch != '%') {
            appendChar(ch);
            continue;
        }
        if (formatPos + 1 >= formatEnd) {
            break;
        }
        char specifier = line[++formatPos];
        if (specifier == 'd') {
            appendFormattedInt(line, argPos);
        } else if (specifier == 'c') {
            appendFormattedChar(line, argPos);
        } else if (specifier == 'f') {
            appendFormattedFloat(line, argPos, floatToken);
        } else if (specifier == 's') {
            appendFormattedString(line, argPos);
        } else if (specifier == '%') {
            appendChar('%');
        }
    }
    appendChar('\n');
}
```

Neither cursor ever moves backward, and string arguments bypass specifier scanning.
The loop touches each byte of the line at most once.

## Complexity

Let `N` be total input bytes and `M` be total output bytes.

The table below breaks down time and space by phase.

| Phase | Time | Space |
| --- | --- | --- |
| Buffered read (`readNextStatement`) | `O(N)` | `O(L)` reusable line buffer (`L < 500`) |
| Format and argument scan (`processStatement`) | `O(N + M)` | `O(1)` extra (reused `floatToken`, 512 B buffer) |
| Buffered write (`flushOutput`) | `O(M)` | 256 KiB static buffer |
| Total | `O(N + M)` | `O(1)` fixed buffers + `O(L)` |

Every input byte is parsed once and every output byte is written once, keeping memory constant regardless of `T`.

A naive solution that repeatedly slices strings and calls `printf` per character pays extra allocations and quadratic copying on dense lines.
The two-cursor pass matches the lower bound of reading the input and writing the output.
