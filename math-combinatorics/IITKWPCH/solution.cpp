#include <cstdio>

namespace {

char buffer[1 << 16];
int bufferLength = 0;
int bufferIndex = 0;

int nextChar() {
    if (bufferIndex == bufferLength) {
        bufferLength = static_cast<int>(std::fread(buffer, 1, sizeof(buffer), stdin));
        bufferIndex = 0;
        if (bufferLength == 0) {
            return -1;
        }
    }
    return static_cast<unsigned char>(buffer[bufferIndex++]);
}

long long nextInt() {
    int c = nextChar();
    while (c != -1 && (c < '0' || c > '9')) {
        c = nextChar();
    }
    if (c == -1) {
        return -1;
    }
    long long value = 0;
    while (c >= '0' && c <= '9') {
        value = value * 10 + (c - '0');
        c = nextChar();
    }
    return value;
}

int nextDigitMask() {
    int c = nextChar();
    while (c != -1 && (c < '0' || c > '9')) {
        c = nextChar();
    }
    if (c == -1) {
        return -1;
    }
    while (c == '0') {
        c = nextChar();
    }
    int mask = 0;
    while (c >= '0' && c <= '9') {
        mask |= 1 << (c - '0');
        c = nextChar();
    }
    return mask;
}

}

int main() {
    long long tests = nextInt();
    for (long long testCase = 0; testCase < tests; ++testCase) {
        int n = static_cast<int>(nextInt());
        long long count[1024] = {0};
        for (int i = 0; i < n; ++i) {
            int mask = nextDigitMask();
            if (mask >= 0) {
                ++count[mask];
            }
        }
        long long total = static_cast<long long>(n) * (n - 1) / 2;
        long long disjoint = count[0] * (count[0] - 1) / 2;
        for (int first = 0; first < 1024; ++first) {
            for (int second = first + 1; second < 1024; ++second) {
                if ((first & second) == 0) {
                    disjoint += count[first] * count[second];
                }
            }
        }
        std::printf("%lld\n", total - disjoint);
    }
    return 0;
}
