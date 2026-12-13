#include <cstdio>
#include <string>
#include <vector>

static std::vector<int> multiply(const std::vector<int>& digits, int factor) {
    std::vector<int> result;
    long long carry = 0;
    for (int digit : digits) {
        long long current = static_cast<long long>(digit) * factor + carry;
        result.push_back(static_cast<int>(current % 10));
        carry = current / 10;
    }
    while (carry > 0) {
        result.push_back(static_cast<int>(carry % 10));
        carry /= 10;
    }
    return result;
}

static std::string render(const std::vector<int>& digits) {
    std::string text;
    text.reserve(digits.size());
    for (auto it = digits.rbegin(); it != digits.rend(); ++it) {
        text.push_back(static_cast<char>('0' + *it));
    }
    return text;
}

static bool is_prime(int value) {
    if (value < 2) {
        return false;
    }
    for (int divisor = 2; static_cast<long long>(divisor) * divisor <= value; ++divisor) {
        if (value % divisor == 0) {
            return false;
        }
    }
    return true;
}

static bool not_greater(const std::string& left, const std::string& right) {
    if (left.size() != right.size()) {
        return left.size() < right.size();
    }
    return left <= right;
}

int main() {
    const std::string limit = "1" + std::string(40, '0');
    std::vector<std::string> primorials;
    primorials.push_back("1");
    std::vector<int> value(1, 1);
    for (int prime = 2;; ++prime) {
        if (!is_prime(prime)) {
            continue;
        }
        value = multiply(value, prime);
        std::string text = render(value);
        primorials.push_back(text);
        if (!not_greater(text, limit)) {
            break;
        }
    }

    char buffer[128];
    while (std::scanf("%127s", buffer) == 1) {
        std::string n(buffer);
        std::size_t start = n.find_first_not_of('0');
        n = start == std::string::npos ? "0" : n.substr(start);
        const std::string* best = &primorials.front();
        for (const std::string& candidate : primorials) {
            if (not_greater(candidate, n)) {
                best = &candidate;
            } else {
                break;
            }
        }
        std::printf("%s\n", best->c_str());
    }
    return 0;
}
