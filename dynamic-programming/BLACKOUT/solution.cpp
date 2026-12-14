#include <algorithm>
#include <cstdio>
#include <vector>

static char input_buffer[1 << 22];
static int input_length = 0;
static int input_position = 0;

static int next_char() {
    if (input_position == input_length) {
        input_length = static_cast<int>(std::fread(input_buffer, 1, sizeof(input_buffer), stdin));
        input_position = 0;
        if (input_length == 0) {
            return -1;
        }
    }
    return static_cast<unsigned char>(input_buffer[input_position++]);
}

static bool next_int(int &value) {
    int character = next_char();
    while (character != -1 && (character < '0' || character > '9') && character != '-') {
        character = next_char();
    }
    if (character == -1) {
        return false;
    }
    bool negative = false;
    if (character == '-') {
        negative = true;
        character = next_char();
    }
    int result = 0;
    while (character >= '0' && character <= '9') {
        result = result * 10 + (character - '0');
        character = next_char();
    }
    value = negative ? -result : result;
    return true;
}

int main() {
    int rows = 0;
    int columns = 0;
    int blackouts = 0;
    int limit = 0;
    if (!next_int(rows) || !next_int(columns) || !next_int(blackouts) || !next_int(limit)) {
        return 0;
    }
    const std::size_t stride = static_cast<std::size_t>(columns) + 1;
    std::vector<long long> prefix(static_cast<std::size_t>(rows + 1) * stride, 0);
    for (int i = 1; i <= rows; ++i) {
        long long row_sum = 0;
        long long *current = prefix.data() + static_cast<std::size_t>(i) * stride;
        const long long *above = prefix.data() + static_cast<std::size_t>(i - 1) * stride;
        for (int j = 1; j <= columns; ++j) {
            int people = 0;
            if (!next_int(people)) {
                return 0;
            }
            row_sum += people;
            current[j] = above[j] + row_sum;
        }
    }
    std::vector<long long> best(static_cast<std::size_t>(limit) + 1, 0);
    for (int query = 0; query < blackouts; ++query) {
        int top = 0;
        int left = 0;
        int bottom = 0;
        int right = 0;
        if (!next_int(top) || !next_int(left) || !next_int(bottom) || !next_int(right)) {
            return 0;
        }
        if (top > bottom) {
            std::swap(top, bottom);
        }
        if (left > right) {
            std::swap(left, right);
        }
        const long long people =
            prefix[static_cast<std::size_t>(bottom) * stride + right]
            - prefix[static_cast<std::size_t>(top - 1) * stride + right]
            - prefix[static_cast<std::size_t>(bottom) * stride + (left - 1)]
            + prefix[static_cast<std::size_t>(top - 1) * stride + (left - 1)];
        const long long area = static_cast<long long>(bottom - top + 1) * (right - left + 1);
        if (people > limit) {
            continue;
        }
        for (int capacity = limit; capacity >= static_cast<int>(people); --capacity) {
            const long long candidate = best[static_cast<std::size_t>(capacity - people)] + area;
            if (candidate > best[static_cast<std::size_t>(capacity)]) {
                best[static_cast<std::size_t>(capacity)] = candidate;
            }
        }
    }
    std::printf("%lld\n", best[static_cast<std::size_t>(limit)]);
    return 0;
}
