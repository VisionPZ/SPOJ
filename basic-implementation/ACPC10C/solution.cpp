#include <cstdio>
#include <iostream>
#include <string>
#include <vector>

static bool evaluate(const std::string &expression) {
    int depth = 0;
    int maxDepth = 0;
    for (char c : expression) {
        if (c == '(') {
            ++depth;
            if (depth > maxDepth) {
                maxDepth = depth;
            }
        } else if (c == ')') {
            --depth;
        }
    }
    std::vector<char> allTrue;
    std::vector<char> anyTrue;
    bool value = false;
    for (char c : expression) {
        if (c == '(') {
            allTrue.push_back(1);
            anyTrue.push_back(0);
        } else if (c == 'T') {
            anyTrue.back() = 1;
        } else if (c == 'F') {
            allTrue.back() = 0;
        } else if (c == ')') {
            const int level = static_cast<int>(allTrue.size()) - 1;
            const bool isAnd = (maxDepth - level - 1) % 2 == 0;
            const bool result = isAnd ? allTrue.back() != 0 : anyTrue.back() != 0;
            allTrue.pop_back();
            anyTrue.pop_back();
            if (allTrue.empty()) {
                value = result;
            } else if (result) {
                anyTrue.back() = 1;
            } else {
                allTrue.back() = 0;
            }
        }
    }
    return value;
}

int main() {
    std::ios::sync_with_stdio(false);
    std::string line;
    int caseNumber = 1;
    while (std::getline(std::cin, line)) {
        std::string compact;
        for (char c : line) {
            if (c != ' ' && c != '\t' && c != '\r') {
                compact.push_back(c);
            }
        }
        if (compact.empty()) {
            continue;
        }
        if (compact == "()") {
            break;
        }
        std::printf("%d. %s\n", caseNumber, evaluate(compact) ? "true" : "false");
        ++caseNumber;
    }
    return 0;
}
