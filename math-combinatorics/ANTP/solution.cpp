#include <cstddef>
#include <cstdio>

namespace {

constexpr long long MOD = 1000000007LL;
constexpr long long INV6 = 166666668LL;
constexpr std::size_t BUFFER_SIZE = 1U << 20U;

char input_buffer[BUFFER_SIZE];
char output_buffer[BUFFER_SIZE];
std::size_t input_length = 0;
std::size_t input_position = 0;
std::size_t output_length = 0;

bool refill_input() {
    input_length = std::fread(input_buffer, 1, BUFFER_SIZE, stdin);
    input_position = 0;
    return input_length != 0;
}

int next_int() {
    for (;;) {
        if (input_position == input_length && !refill_input()) {
            return -1;
        }
        if (input_buffer[input_position] > ' ') {
            break;
        }
        ++input_position;
    }
    int value = 0;
    for (;;) {
        if (input_position == input_length && !refill_input()) {
            return value;
        }
        const char digit = input_buffer[input_position];
        if (digit < '0' || digit > '9') {
            return value;
        }
        value = value * 10 + (digit - '0');
        ++input_position;
    }
}

void flush_output() {
    if (output_length != 0) {
        std::fwrite(output_buffer, 1, output_length, stdout);
        output_length = 0;
    }
}

void append_number(long long value) {
    if (output_length + 16 > BUFFER_SIZE) {
        flush_output();
    }
    char digits[16];
    std::size_t count = 0;
    if (value == 0) {
        digits[count++] = '0';
    }
    while (value > 0) {
        digits[count++] = static_cast<char>('0' + value % 10);
        value /= 10;
    }
    while (count > 0) {
        output_buffer[output_length++] = digits[--count];
    }
    output_buffer[output_length++] = '\n';
}

long long compositions(long long total) {
    if (total < 3) {
        return 0;
    }
    long long product = (total % MOD) * ((total - 1) % MOD) % MOD;
    product = product * ((total - 2) % MOD) % MOD;
    return product * INV6 % MOD;
}

}

int main() {
    const int test_count = next_int();
    for (int index = 0; index < test_count; ++index) {
        const int x = next_int();
        const int y = next_int();
        if (x < 0 || y < 0) {
            break;
        }
        const long long answer = (compositions(y) - compositions(x - 1) + MOD) % MOD;
        append_number(answer);
    }
    flush_output();
    return 0;
}
