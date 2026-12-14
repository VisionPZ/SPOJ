#include <algorithm>
#include <cstdio>
#include <vector>

namespace {

constexpr int kBufferSize = 1 << 16;

char buffer[kBufferSize];
int position = 0;
int length = 0;

bool fill()
{
    length = static_cast<int>(std::fread(buffer, 1, kBufferSize, stdin));
    position = 0;
    return length != 0;
}

int nextChar()
{
    if (position == length && !fill()) {
        return -1;
    }
    return static_cast<unsigned char>(buffer[position++]);
}

bool readInt(int &value)
{
    int current = nextChar();
    while (current != -1 && current <= ' ') {
        current = nextChar();
    }
    if (current == -1) {
        return false;
    }
    int result = 0;
    while (current > ' ') {
        result = result * 10 + (current - '0');
        current = nextChar();
    }
    value = result;
    return true;
}

}

int main()
{
    std::vector<int> shifted;
    int n = 0;
    while (readInt(n) && n != 0) {
        shifted.resize(n);
        for (int i = 0; i < n; ++i) {
            int x = 0;
            if (!readInt(x)) {
                return 1;
            }
            shifted[i] = x - i;
        }
        std::nth_element(shifted.begin(), shifted.begin() + n / 2, shifted.end());
        const int median = shifted[n / 2];
        long long total = 0;
        for (int i = 0; i < n; ++i) {
            const int value = shifted[i];
            total += value > median ? value - median : median - value;
        }
        std::printf("%lld\n", total);
    }
    return 0;
}
