#include <cstdio>
#include <cstring>
#include <vector>

namespace {

const int LIMIT = 10000000;
const int ROOT_LIMIT = 46341;

struct Reader {
    const char* cursor;
    const char* finish;

    bool next(int& value) {
        while (cursor < finish && (*cursor < '0' || *cursor > '9') && *cursor != '-') ++cursor;
        if (cursor >= finish) return false;
        bool negative = *cursor == '-';
        if (negative) ++cursor;
        long long magnitude = 0;
        while (cursor < finish && *cursor >= '0' && *cursor <= '9') {
            magnitude = magnitude * 10 + (*cursor - '0');
            ++cursor;
        }
        value = static_cast<int>(negative ? -magnitude : magnitude);
        return true;
    }
};

std::vector<char> readInput() {
    std::vector<char> data;
    char chunk[1 << 16];
    size_t got;
    while ((got = std::fread(chunk, 1, sizeof chunk, stdin)) > 0) {
        data.insert(data.end(), chunk, chunk + got);
    }
    return data;
}

}

int main() {
    std::vector<char> data = readInput();
    if (data.empty()) return 0;
    Reader reader{data.data(), data.data() + data.size()};
    int tests = 0;
    if (!reader.next(tests)) return 0;
    std::vector<int> queries;
    if (tests > 0) queries.reserve(static_cast<size_t>(tests));
    int value = 0;
    for (int index = 0; index < tests; ++index) {
        reader.next(value);
        queries.push_back(value);
    }

    int highest = 1;
    for (int query : queries) {
        if (query > highest) highest = query;
    }
    int limit = highest < LIMIT ? highest : LIMIT;

    std::vector<unsigned char> exponent(static_cast<size_t>(limit) + 1, 0);
    std::vector<signed char> balance(static_cast<size_t>(limit) + 1, 0);
    std::vector<int> primes;
    primes.reserve(static_cast<size_t>(limit) / 10 + 16);
    for (int i = 2; i <= limit; ++i) {
        if (exponent[i] == 0) {
            exponent[i] = 1;
            balance[i] = -1;
            primes.push_back(i);
        }
        for (int prime : primes) {
            long long product = static_cast<long long>(i) * prime;
            if (product > limit) break;
            int composite = static_cast<int>(product);
            if (i % prime == 0) {
                exponent[composite] = static_cast<unsigned char>(exponent[i] + 1);
                balance[composite] = static_cast<signed char>(
                    balance[i] + ((exponent[composite] & 1) ? -2 : 2));
                break;
            }
            exponent[composite] = 1;
            balance[composite] = static_cast<signed char>(balance[i] - 1);
        }
    }

    std::vector<int> smallPrimes;
    for (int query : queries) {
        if (query > limit) {
            std::vector<bool> composite(ROOT_LIMIT + 1, false);
            for (int i = 2; i <= ROOT_LIMIT; ++i) {
                if (composite[i]) continue;
                smallPrimes.push_back(i);
                for (long long multiple = static_cast<long long>(i) * i;
                     multiple <= ROOT_LIMIT; multiple += i) {
                    composite[static_cast<size_t>(multiple)] = true;
                }
            }
            break;
        }
    }

    auto isPsycho = [&](int number) {
        if (number <= 1) return false;
        if (number <= limit) return balance[number] > 0;
        int remaining = number;
        int even = 0;
        int odd = 0;
        for (int prime : smallPrimes) {
            if (static_cast<long long>(prime) * prime > remaining) break;
            if (remaining % prime == 0) {
                int power = 0;
                do {
                    remaining /= prime;
                    ++power;
                } while (remaining % prime == 0);
                if (power & 1) {
                    ++odd;
                } else {
                    ++even;
                }
            }
        }
        if (remaining > 1) ++odd;
        return even > odd;
    };

    std::vector<char> output(queries.size() * 16 + 1);
    char* write = output.data();
    for (int query : queries) {
        if (isPsycho(query)) {
            std::memcpy(write, "Psycho Number\n", 14);
            write += 14;
        } else {
            std::memcpy(write, "Ordinary Number\n", 16);
            write += 16;
        }
    }
    size_t length = static_cast<size_t>(write - output.data());
    if (length > 0 && std::fwrite(output.data(), 1, length, stdout) != length) return 1;
    return 0;
}
