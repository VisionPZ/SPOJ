# TRUTHORL — Truth Or Lie (SPOJ)

<https://www.spoj.com/problems/TRUTHORL/>

## Problem

Each person names two yes-or-no questions and one answer for each. Exactly one of the two named answers is true. Count the truth assignments for the `m` questions that satisfy each person.

The first integer is the number of test cases. Each case starts with `n` people and `m` questions, then `n` lines of four integers a b c d. The answer to question `a` is `b`, and the answer to question `c` is `d`; 1 means yes and 0 means no.

If no assignment survives, print `No Inference`. If all 2 to the power of `m` assignments survive, also print `No Inference`. Otherwise print the number of surviving assignments.

| item | bound |
|---|---|
| people `n` | at most 10000 |
| questions `m` | at most 200 |
| answers `b` and `d` | 0 or 1 |
| judge limit | 194 ms, 1536 MB |

The count can reach 2 to the power of 199, so it needs decimal expansion. Let `x_i` be the truth value of question `i`, and let `xor` mean addition modulo two.

Sample input:

```
2
2 2
1 1 2 0
1 1 2 1
4 4
1 1 2 1
1 1 3 0
2 1 4 1
3 1 4 0
```

Sample output:

```
No Inference
2
```

## Idea

Treat each person as a parity equation between two questions. A disjoint-set structure with one parity bit per parent merges the linked questions and detects contradictions. A consistent set of equations with `componentCount` free components has exactly 2 to the power of `componentCount` surviving assignments.

The cost of one person is one merge.

| item | bound |
|---|---|
| merge cost | inverse Ackermann amortized |
| power table | 201 entries, built once per run |

The solution reads the whole input in one block, writes answers in a 128 KiB block, and stores each power of two as decimal text.

## Why It Works

1. A person is correct on exactly one of two questions, so the truth values of those answers differ.
2. Write that fact as x_a xor x_c = 1 xor b xor d, an equation over GF(2).
3. A union-find parent stores the xor between a node and its parent.
4. Path compression accumulates parities, so two roots reveal the xor between their components.
5. A repeated equation with a different parity means zero assignments survive, so the case prints `No Inference`.
6. A merge between two roots lowers the number of free components by one.
7. A consistent system with `componentCount` components has exactly 2 to the power of `componentCount` assignments, because each component has two mirror solutions.
8. When `componentCount` equals `questionCount`, no person linked two different questions. The people rule out nothing and all 2 to the power of `questionCount` assignments survive, so the case prints `No Inference`.
9. Otherwise the answer is `powerTexts[componentCount]`, an exact decimal string.

The table names the values used in the code.

| term | meaning |
|---|---|
| `requiredParity` | parity required by one person |
| `parentOf` | union-find parent for each question |
| `parityToParent` | xor from a question to its parent |
| `componentSize` | size of each root component |
| `componentCount` | number of free components |
| `powerTexts` | decimal text of each power of two |

The worked example uses the second sample case. The script derives four equations and one free component.

```
person 1: x1 xor x2 = 1
person 2: x1 xor x3 = 0
person 3: x2 xor x4 = 1
person 4: x3 xor x4 = 0
components = 1
assignments = 2
```

The count is 2, which is less than 2 to the power of 4, so the case prints `2`. The first sample case forces both x1 xor x2 = 0 and x1 xor x2 = 1, so it prints `No Inference`. A case with no people and two questions leaves 4 assignments alive, which equals 2 to the power of 2, so it also prints `No Inference`.

## Code

**Input reader.** One pass over the input bytes, with no per-line calls and no allocation per number.

```cpp
static int readInteger() {
    while (inputCursor < inputEnd && (*inputCursor < '0' || *inputCursor > '9') && *inputCursor != '-') {
        ++inputCursor;
    }
    bool negativeSign = false;
    if (inputCursor < inputEnd && *inputCursor == '-') {
        negativeSign = true;
        ++inputCursor;
    }
    int value = 0;
    while (inputCursor < inputEnd && *inputCursor >= '0' && *inputCursor <= '9') {
        value = value * 10 + (*inputCursor - '0');
        ++inputCursor;
    }
    return negativeSign ? -value : value;
}
```

**Parity union-find.** Path compression folds the parity on the way back to the root.

```cpp
static int findRoot(int node) {
    if (parentOf[node] != node) {
        int oldParent = parentOf[node];
        int root = findRoot(oldParent);
        parityToParent[node] ^= parityToParent[oldParent];
        parentOf[node] = root;
    }
    return parentOf[node];
}
```

**Decimal powers.** The table is built once for exponents 0 to 200 by doubling each string in place.

```cpp
static void buildPowerTexts() {
    powerTexts[0][0] = '1';
    powerTexts[0][1] = '\0';
    powerLengths[0] = 1;
    for (int exponent = 1; exponent <= maximumQuestionCount; ++exponent) {
        char *previousText = powerTexts[exponent - 1];
        char *currentText = powerTexts[exponent];
        int currentLength = powerLengths[exponent - 1];
        int carry = 0;
        for (int digitIndex = currentLength - 1; digitIndex >= 0; --digitIndex) {
            int doubledDigit = 2 * (previousText[digitIndex] - '0') + carry;
            currentText[digitIndex] = char('0' + doubledDigit % 10);
            carry = doubledDigit / 10;
        }
        currentText[currentLength] = '\0';
        if (carry > 0) {
            memmove(currentText + 1, currentText, currentLength + 1);
            currentText[0] = char('0' + carry);
            ++currentLength;
        }
        powerLengths[exponent] = currentLength;
    }
}
```

**Case processing.** Each person adds one parity constraint. The final component count selects the printed text.

```cpp
int main() {
    char *inputData = loadInput();
    (void)inputData;
    buildPowerTexts();
    int caseCount = readInteger();
    for (int caseIndex = 0; caseIndex < caseCount; ++caseIndex) {
        int personCount = readInteger();
        int questionCount = readInteger();
        for (int questionIndex = 0; questionIndex < questionCount; ++questionIndex) {
            parentOf[questionIndex] = questionIndex;
            parityToParent[questionIndex] = 0;
            componentSize[questionIndex] = 1;
        }
        bool consistent = true;
        for (int personIndex = 0; personIndex < personCount; ++personIndex) {
            int firstQuestion = readInteger() - 1;
            int firstAnswer = readInteger();
            int secondQuestion = readInteger() - 1;
            int secondAnswer = readInteger();
            if (!consistent) {
                continue;
            }
            int requiredParity = 1 ^ firstAnswer ^ secondAnswer;
            int firstRoot = findRoot(firstQuestion);
            int firstParity = parityToParent[firstQuestion];
            int secondRoot = findRoot(secondQuestion);
            int secondParity = parityToParent[secondQuestion];
            if (firstRoot == secondRoot) {
                if ((firstParity ^ secondParity) != requiredParity) {
                    consistent = false;
                }
            } else {
                int rootParity = firstParity ^ secondParity ^ requiredParity;
                if (componentSize[firstRoot] < componentSize[secondRoot]) {
                    parentOf[firstRoot] = secondRoot;
                    parityToParent[firstRoot] = rootParity;
                    componentSize[secondRoot] += componentSize[firstRoot];
                } else {
                    parentOf[secondRoot] = firstRoot;
                    parityToParent[secondRoot] = rootParity;
                    componentSize[firstRoot] += componentSize[secondRoot];
                }
            }
        }
        if (!consistent) {
            writeBytes("No Inference\n", 13);
            continue;
        }
        int componentCount = 0;
        for (int questionIndex = 0; questionIndex < questionCount; ++questionIndex) {
            if (parentOf[questionIndex] == questionIndex) {
                ++componentCount;
            }
        }
        if (componentCount == questionCount) {
            writeBytes("No Inference\n", 13);
        } else {
            writeBytes(powerTexts[componentCount], powerLengths[componentCount]);
            writeBytes("\n", 1);
        }
    }
    fwrite(outputBlock, 1, outputLength, stdout);
    return 0;
}
```

## Complexity

Each person performs two finds, and each case reads one precomputed power.

| phase | time | space |
|---|---|---|
| input read | one pass over all integers | one input buffer |
| power table | 201 doublings, built once per run | 201 short strings |
| parity merging | near linear in people plus questions | three arrays of `m` integers |

The three arrays are the main per-case working storage.

| measure | Big O |
|---|---|
| table build | O(m^2) once per run |
| per case | O((n + m) alpha(m)) |
| space | O(m) |

Enumerating all combinations costs exponential time, while parity merging stays near linear.
