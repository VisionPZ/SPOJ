# INDEXGEN — Index Generation (SPOJ)

https://www.spoj.com/problems/INDEXGEN/

## Problem

Read a document that has index markers embedded in its text, and produce a book-style index sorted by case-insensitive primary and secondary entry names.

The input is one or more documents. Each document is one or more lines of ASCII text ended by a line containing only `*`. The input ends with a line containing only `**`. Page numbers start at 1, and each `&` advances the page by 1. Markers look like `{text%primary$secondary}`: `text` is the indexed text, `%primary` is an optional replacement for the primary entry, and `$secondary` is an optional secondary entry. Spaces immediately next to `{`, `}`, `%` or `$` are ignored. A marker without `%` uses `text` as the primary entry. A marker with `$secondary` adds a page reference to that secondary entry; without it, the reference goes to the primary entry. Newlines inside a marker become single spaces.

| Item | Value |
|------|-------|
| Markers per document | ≤100 |
| Primary entries per document | ≤20 |
| Secondaries per primary | ≤5 |
| Page references per entry | ≤10 |
| `&` per document | ≤500 |
| Marker length (after newline→space) | ≤79 |
| Input line length | ≤79 |

DOCUMENT 1

DOCUMENT 2
Dr. Seuss, 3
fish
+ azure, 2
+ binary, 1
+ scarlet, 2
+ unary, 1
DOCUMENT 3
document, 3, 10
Judge, 10
simple, 1, 10
+ adverb, 4
vision, 5, 10

## Idea

Treat each marker as a note card with three fields (text, optional primary, optional secondary). The trick is to read the whole input into one buffer and walk it once, extracting markers and page breaks on the fly. The naive way writes per-line output and re-allocates strings for each marker. Instead, we collect entries into a fixed-size array and flush one big output buffer at the end.

## Why It Works

1. Every `{` opens a marker and every `}` closes it. The scanner advances past `{`, copies characters until `}`, and converts newlines to spaces as it goes.
2. Spaces adjacent to `{`, `}`, `%`, and `$` carry no meaning. The program trims them before splitting the marker into parts.
3. The three fields appear in order: text, then `%primary`, then `$secondary`. Only `%` and `$` that fall after each other (when both are present) are the real delimiters.
4. Case-insensitive sorting uses `strcasecmp` for primary and secondary names alike.
5. Page references stay sorted because each new page number is inserted at the correct position inside a 10-element array, never rebuilt from scratch.

Worked example for the first marker in the sample: `{fish $unary}`. After stripping spaces around `{` and `$`, the text is `fish` and the secondary is `unary`. The marker is on page 1, so `fish` gets no page reference and `unary` gets page 1. Two markers later, `{fish $scarlet}` is on page 2 (one `&` before it), so `scarlet` gets page 2. The final output groups all `fish` secondaries alphabetically.

## Code

```cpp
struct PageRef {
  int pages[10];
  int count;
};
```
Holds up to 10 unique page numbers, sorted on insert.

```cpp
struct SecondaryEntry {
  char name[80];
  PageRef refs;
};

struct PrimaryEntry {
  char name[80];
  PageRef refs;
  SecondaryEntry secondaries[5];
  int secondaryCount;
};

struct Document {
  PrimaryEntry primaries[20];
  int primaryCount;
};
```
Fixed-size arrays match the problem limits (20 primaries, 5 secondaries, 10 pages). No heap allocation needed.

```cpp
static void normalizeAndSplit(char* buf, int blen,
    const char** primaryOut, const char** secondaryOut) {
```
Finds `%` and `$`, trims surrounding spaces, and returns pointers into static buffers for the primary and secondary names.

```cpp
static void processMarker(Document* doc,
    const char* rawText, int rawLen) {
```
Normalizes newlines and spaces inside the marker, then calls `normalizeAndSplit`. Looks up the primary entry (creating one if missing), then adds the page reference to either the primary or the matching secondary entry.

```cpp
int main() {
  readAll();
  ...
  while (readPos < inputLen) {
    // Process one document
    while (readPos < inputLen) {
      char c = inputBuf[readPos];
      if (c == '*') {  /* document boundary or ** */
      } else if (c == '{') {  /* marker start */
      } else if (c == '&') {  /* page break */
      } else { ++readPos; }
    }
    // Sort entries, increment docCount
  }
  // Output all documents
}
```
Outer loop runs once per document. The inner loop walks the buffer character by character, handling `{`, `}`, `&`, and `*` as special tokens. Everything else is skipped. After each document, `qsort` orders primary entries and their secondaries case-insensitively. A single output loop prints `DOCUMENT i` followed by the sorted index.

```cpp
static void writeInt(int v) {
  char buf[12];
  int len = 0;
  if (v == 0) buf[len++] = '0';
  else {
    while (v > 0) { buf[len++] = '0' + (v % 10); v /= 10; }
    for (int i = 0; i < len / 2; ++i) ...
  }
  ...
}
```
Hand-written integer formatter that appends to the output buffer without allocating.

```cpp
  writeStr(pr->name);
  if (pr->refs.count > 0) {
    writeStr(", ");
    for (int r = 0; r < pr->refs.count; ++r) {
      if (r > 0) writeStr(", ");
      writeInt(pr->refs.pages[r]);
    }
  }
  writeStr("\n");
```
Output format: primary name, optional comma-separated page refs, then a newline. Secondaries use the same format with a leading `+ `.

## Complexity

| Phase | Time | Space |
|-------|------|-------|
| Input read | O(N) for N bytes | O(N) |
| Marker extraction | O(M) for M markers | O(80) per marker |
| Sort per document | O(P log P + S log S) for P primaries, S secondaries | O(1) in-place |
| Output | O(R) for R bytes | O(R) buffer |

Total time O(N + M + P log P). Each character is examined once during parsing. Sorting at most 20 primaries and 5 secondaries per primary costs negligible time. The naive approach would rebuild entries per case and flush per line, adding overhead that grows with the number of page references; here the cost is one pass through the input and one final write.