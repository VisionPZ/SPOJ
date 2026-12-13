#include <cstdio>
#include <cstddef>

static char input[1 << 25];
static char output[1 << 22];

int main() {
    const std::size_t length = std::fread(input, 1, sizeof(input), stdin);
    std::size_t position = 0;
    auto next_value = [&position, length](unsigned long long &value) -> bool {
        while (position < length && (input[position] < '0' || input[position] > '9')) {
            ++position;
        }
        if (position >= length) {
            return false;
        }
        value = 0;
        while (position < length && input[position] >= '0' && input[position] <= '9') {
            value = value * 10 + static_cast<unsigned long long>(input[position] - '0');
            ++position;
        }
        return true;
    };
    unsigned long long cases = 0;
    if (!next_value(cases)) {
        return 0;
    }
    std::size_t written = 0;
    for (unsigned long long index = 0; index < cases; ++index) {
        unsigned long long n = 0;
        if (!next_value(n)) {
            return 1;
        }
        const unsigned long long remainder = (n % 11) * 3 % 11;
        if (remainder >= 10) {
            output[written++] = '1';
            output[written++] = '0';
        } else {
            output[written++] = static_cast<char>('0' + remainder);
        }
        output[written++] = '\n';
    }
    std::fwrite(output, 1, written, stdout);
    return 0;
}
