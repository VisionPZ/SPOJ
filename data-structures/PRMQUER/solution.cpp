#include <bitset>
#include <cstdio>
#include <vector>

static const int PRIME_LIMIT = 10000000;
static std::bitset<PRIME_LIMIT + 1> compositeFlag;
static int elementCount = 0;
static std::vector<int> primeCount;
static std::vector<int> assignTag;
static std::vector<int> leafValue;

static bool good(int value) {
    return value >= 2 && value <= PRIME_LIMIT && !compositeFlag[value];
}

static void build(int node, int left, int right) {
    assignTag[node] = -1;
    if (left == right) {
        primeCount[node] = good(leafValue[left]) ? 1 : 0;
        return;
    }
    int middle = (left + right) / 2;
    build(node * 2, left, middle);
    build(node * 2 + 1, middle + 1, right);
    primeCount[node] = primeCount[node * 2] + primeCount[node * 2 + 1];
}

static void apply(int node, int left, int right, int value) {
    assignTag[node] = value;
    primeCount[node] = good(value) ? right - left + 1 : 0;
}

static void push(int node, int left, int right) {
    if (assignTag[node] < 0 || left == right) {
        return;
    }
    int middle = (left + right) / 2;
    apply(node * 2, left, middle, assignTag[node]);
    apply(node * 2 + 1, middle + 1, right, assignTag[node]);
    assignTag[node] = -1;
}

static void rangeAssign(int node, int left, int right, int queryLeft, int queryRight, int value) {
    if (queryLeft <= left && right <= queryRight) {
        apply(node, left, right, value);
        return;
    }
    push(node, left, right);
    int middle = (left + right) / 2;
    if (queryLeft <= middle) {
        rangeAssign(node * 2, left, middle, queryLeft, queryRight, value);
    }
    if (queryRight > middle) {
        rangeAssign(node * 2 + 1, middle + 1, right, queryLeft, queryRight, value);
    }
    primeCount[node] = primeCount[node * 2] + primeCount[node * 2 + 1];
}

static void pointAdd(int node, int left, int right, int position, int delta) {
    if (left == right) {
        int current = assignTag[node] >= 0 ? assignTag[node] : leafValue[left];
        current += delta;
        leafValue[left] = current;
        assignTag[node] = -1;
        primeCount[node] = good(current) ? 1 : 0;
        return;
    }
    push(node, left, right);
    int middle = (left + right) / 2;
    if (position <= middle) {
        pointAdd(node * 2, left, middle, position, delta);
    } else {
        pointAdd(node * 2 + 1, middle + 1, right, position, delta);
    }
    primeCount[node] = primeCount[node * 2] + primeCount[node * 2 + 1];
}

static int rangeQuery(int node, int left, int right, int queryLeft, int queryRight) {
    if (queryLeft <= left && right <= queryRight) {
        return primeCount[node];
    }
    push(node, left, right);
    int middle = (left + right) / 2;
    int result = 0;
    if (queryLeft <= middle) {
        result += rangeQuery(node * 2, left, middle, queryLeft, queryRight);
    }
    if (queryRight > middle) {
        result += rangeQuery(node * 2 + 1, middle + 1, right, queryLeft, queryRight);
    }
    return result;
}

int main() {
    for (int number = 2; number * number <= PRIME_LIMIT; ++number) {
        if (compositeFlag[number]) {
            continue;
        }
        for (int multiple = number * number; multiple <= PRIME_LIMIT; multiple += number) {
            compositeFlag[multiple] = true;
        }
    }
    int queryCount = 0;
    if (std::scanf("%d %d", &elementCount, &queryCount) != 2) {
        return 0;
    }
    leafValue.assign(elementCount + 1, 0);
    for (int index = 1; index <= elementCount; ++index) {
        if (std::scanf("%d", &leafValue[index]) != 1) {
            return 0;
        }
    }
    primeCount.assign(4 * elementCount + 4, 0);
    assignTag.assign(4 * elementCount + 4, -1);
    build(1, 1, elementCount);
    for (int query = 0; query < queryCount; ++query) {
        char operation = 0;
        if (std::scanf(" %c", &operation) != 1) {
            return 0;
        }
        if (operation == 'A') {
            int value = 0;
            int position = 0;
            if (std::scanf("%d %d", &value, &position) != 2) {
                return 0;
            }
            pointAdd(1, 1, elementCount, position, value);
        } else if (operation == 'R') {
            int value = 0;
            int left = 0;
            int right = 0;
            if (std::scanf("%d %d %d", &value, &left, &right) != 3) {
                return 0;
            }
            rangeAssign(1, 1, elementCount, left, right, value);
        } else if (operation == 'Q') {
            int left = 0;
            int right = 0;
            if (std::scanf("%d %d", &left, &right) != 2) {
                return 0;
            }
            std::printf("%d\n", rangeQuery(1, 1, elementCount, left, right));
        }
    }
    return 0;
}
