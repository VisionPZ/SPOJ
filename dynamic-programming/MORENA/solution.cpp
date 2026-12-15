#include <cstdio>

static char inputBuffer[1 << 16];
static int inputPosition = 0;
static int inputAvailable = 0;

static int readChar() {
    if (inputPosition == inputAvailable) {
        inputAvailable = static_cast<int>(std::fread(inputBuffer, 1, sizeof(inputBuffer), stdin));
        inputPosition = 0;
        if (inputAvailable <= 0) {
            return -1;
        }
    }
    return static_cast<unsigned char>(inputBuffer[inputPosition++]);
}

static bool readLongLong(long long &value) {
    int c = readChar();
    while (c == ' ' || c == '\n' || c == '\r' || c == '\t') {
        c = readChar();
    }
    if (c == -1) {
        return false;
    }
    bool negative = false;
    if (c == '-') {
        negative = true;
        c = readChar();
    } else if (c == '+') {
        c = readChar();
    }
    unsigned long long magnitude = 0;
    while (c >= '0' && c <= '9') {
        magnitude = magnitude * 10 + static_cast<unsigned long long>(c - '0');
        c = readChar();
    }
    value = negative ? -static_cast<long long>(magnitude) : static_cast<long long>(magnitude);
    return true;
}

int main() {
    long long count = 0;
    if (!readLongLong(count) || count <= 0) {
        return 0;
    }
    long long previous = 0;
    long long up = 1;
    long long down = 1;
    for (long long index = 0; index < count; ++index) {
        long long current = 0;
        if (!readLongLong(current)) {
            break;
        }
        if (index > 0) {
            if (current > previous) {
                up = down + 1;
            } else if (current < previous) {
                down = up + 1;
            }
        }
        previous = current;
    }
    std::printf("%lld\n", up > down ? up : down);
    return 0;
}
