#include <algorithm>
#include <cstdio>
#include <iostream>
#include <string>
#include <utility>
#include <vector>

namespace {

const int kSeparatorBase = 1000;

class FenwickTree {
  public:
    explicit FenwickTree(int size) : size_(size), tree_(size + 1, 0) {}

    void add(int index, int delta) {
        for (int i = index + 1; i <= size_; i += i & -i) {
            tree_[i] += delta;
        }
    }

    int prefixSum(int end) const {
        int sum = 0;
        for (int i = end; i > 0; i -= i & -i) {
            sum += tree_[i];
        }
        return sum;
    }

  private:
    int size_;
    std::vector<int> tree_;
};

std::vector<int> buildSuffixArray(const std::vector<int>& text) {
    const int size = static_cast<int>(text.size());
    std::vector<int> order(size);
    std::vector<int> rank(size);
    std::vector<int> nextRank(size);
    int highest = 0;
    for (int i = 0; i < size; ++i) {
        if (text[i] > highest) {
            highest = text[i];
        }
    }
    std::vector<int> bucket(highest + 1, 0);
    for (int i = 0; i < size; ++i) {
        ++bucket[text[i]];
    }
    for (int i = 1; i <= highest; ++i) {
        bucket[i] += bucket[i - 1];
    }
    for (int i = size - 1; i >= 0; --i) {
        order[--bucket[text[i]]] = i;
    }
    int classes = 1;
    rank[order[0]] = 0;
    for (int i = 1; i < size; ++i) {
        if (text[order[i]] != text[order[i - 1]]) {
            ++classes;
        }
        rank[order[i]] = classes - 1;
    }
    for (int step = 1; step < size && classes < size; step <<= 1) {
        std::vector<int> shifted(size);
        for (int i = 0; i < size; ++i) {
            int position = order[i] - step;
            if (position < 0) {
                position += size;
            }
            shifted[i] = position;
        }
        std::vector<int> counter(classes, 0);
        for (int i = 0; i < size; ++i) {
            ++counter[rank[shifted[i]]];
        }
        for (int i = 1; i < classes; ++i) {
            counter[i] += counter[i - 1];
        }
        for (int i = size - 1; i >= 0; --i) {
            order[--counter[rank[shifted[i]]]] = shifted[i];
        }
        nextRank[order[0]] = 0;
        int updated = 1;
        for (int i = 1; i < size; ++i) {
            const int previous = order[i - 1];
            const int current = order[i];
            const int previousSecond =
                previous + step < size ? rank[previous + step] : -1;
            const int currentSecond =
                current + step < size ? rank[current + step] : -1;
            if (rank[previous] != rank[current] ||
                previousSecond != currentSecond) {
                ++updated;
            }
            nextRank[current] = updated - 1;
        }
        rank.swap(nextRank);
        classes = updated;
    }
    return order;
}

struct PendingQuery {
    int right;
    int left;
    int index;
};

}

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    std::string line;
    if (!std::getline(std::cin, line)) {
        return 0;
    }
    int stringCount = 0;
    int queryCount = 0;
    if (std::sscanf(line.c_str(), "%d %d", &stringCount, &queryCount) != 2) {
        return 0;
    }
    std::vector<std::string> strings(stringCount);
    for (int i = 0; i < stringCount; ++i) {
        if (!std::getline(std::cin, strings[i])) {
            strings[i].clear();
        }
        if (!strings[i].empty() && strings[i].back() == '\r') {
            strings[i].pop_back();
        }
    }
    std::vector<std::string> queries(queryCount);
    for (int i = 0; i < queryCount; ++i) {
        if (!std::getline(std::cin, queries[i])) {
            queries[i].clear();
        }
        if (!queries[i].empty() && queries[i].back() == '\r') {
            queries[i].pop_back();
        }
    }

    std::vector<int> joined;
    std::vector<int> owner;
    joined.reserve(110001);
    owner.reserve(110001);
    for (int i = 0; i < stringCount; ++i) {
        for (const char character : strings[i]) {
            joined.push_back(
                static_cast<int>(static_cast<unsigned char>(character)) + 1);
            owner.push_back(i);
        }
        joined.push_back(kSeparatorBase + i);
        owner.push_back(-1);
    }
    joined.push_back(0);
    owner.push_back(-1);

    const int total = static_cast<int>(joined.size());
    const std::vector<int> order = buildSuffixArray(joined);
    std::vector<int> documentOfOrder(total);
    for (int i = 0; i < total; ++i) {
        documentOfOrder[i] = owner[order[i]];
    }

    const int upperValue = kSeparatorBase + stringCount + 1;

    std::vector<int> pattern;
    std::vector<int> upperPattern;
    auto lowerBound = [&](const std::vector<int>& wanted) {
        int low = 0;
        int high = total;
        const int length = static_cast<int>(wanted.size());
        while (low < high) {
            const int middle = (low + high) / 2;
            const int suffix = order[middle];
            bool less = false;
            for (int j = 0; j < length; ++j) {
                const int position = suffix + j;
                if (position >= total) {
                    less = true;
                    break;
                }
                if (joined[position] != wanted[j]) {
                    less = joined[position] < wanted[j];
                    break;
                }
            }
            if (less) {
                low = middle + 1;
            } else {
                high = middle;
            }
        }
        return low;
    };

    std::vector<int> answers(queryCount, 0);
    std::vector<PendingQuery> pending;
    pending.reserve(queryCount);
    for (int i = 0; i < queryCount; ++i) {
        if (queries[i].empty()) {
            answers[i] = stringCount;
            continue;
        }
        pattern.clear();
        for (const char character : queries[i]) {
            pattern.push_back(
                static_cast<int>(static_cast<unsigned char>(character)) + 1);
        }
        upperPattern = pattern;
        upperPattern.push_back(upperValue);
        const int left = lowerBound(pattern);
        const int right = lowerBound(upperPattern);
        if (left < right) {
            pending.push_back(PendingQuery{right, left, i});
        }
    }

    std::sort(pending.begin(), pending.end(),
              [](const PendingQuery& first, const PendingQuery& second) {
                  return first.right < second.right;
              });
    FenwickTree tree(total);
    std::vector<int> lastPosition(stringCount, -1);
    int scanned = 0;
    for (const PendingQuery& item : pending) {
        while (scanned < item.right) {
            const int document = documentOfOrder[scanned];
            if (document >= 0) {
                if (lastPosition[document] >= 0) {
                    tree.add(lastPosition[document], -1);
                }
                tree.add(scanned, 1);
                lastPosition[document] = scanned;
            }
            ++scanned;
        }
        answers[item.index] =
            tree.prefixSum(item.right) - tree.prefixSum(item.left);
    }

    std::string output;
    output.reserve(static_cast<std::size_t>(queryCount) * 7);
    for (int i = 0; i < queryCount; ++i) {
        output += std::to_string(answers[i]);
        output.push_back('\n');
    }
    std::fwrite(output.data(), 1, output.size(), stdout);
    return 0;
}
