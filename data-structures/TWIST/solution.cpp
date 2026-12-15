#include <cstdio>
#include <utility>

namespace {

struct Node {
    int value;
    unsigned priority;
    int size;
    bool reversed;
    Node* left;
    Node* right;
};

constexpr int MAX_NODES = 100005;
Node pool[MAX_NODES];
int poolSize = 0;
unsigned rngState = 2463534242u;

unsigned nextRandom() {
    rngState ^= rngState << 13;
    rngState ^= rngState >> 17;
    rngState ^= rngState << 5;
    return rngState;
}

int sizeOf(const Node* node) { return node ? node->size : 0; }

void applyReverse(Node* node) {
    if (!node) return;
    node->reversed = !node->reversed;
    std::swap(node->left, node->right);
}

void push(Node* node) {
    if (node && node->reversed) {
        applyReverse(node->left);
        applyReverse(node->right);
        node->reversed = false;
    }
}

void pull(Node* node) {
    if (node) node->size = 1 + sizeOf(node->left) + sizeOf(node->right);
}

Node* merge(Node* first, Node* second) {
    if (!first) return second;
    if (!second) return first;
    if (first->priority > second->priority) {
        push(first);
        first->right = merge(first->right, second);
        pull(first);
        return first;
    }
    push(second);
    second->left = merge(first, second->left);
    pull(second);
    return second;
}

void split(Node* root, int count, Node*& first, Node*& second) {
    if (!root) {
        first = nullptr;
        second = nullptr;
        return;
    }
    push(root);
    if (sizeOf(root->left) < count) {
        split(root->right, count - sizeOf(root->left) - 1, root->right, second);
        first = root;
    } else {
        split(root->left, count, first, root->left);
        second = root;
    }
    pull(root);
}

void collect(Node* node, int* output, int& position) {
    if (!node) return;
    push(node);
    collect(node->left, output, position);
    output[position++] = node->value;
    collect(node->right, output, position);
}

}

int main() {
    int n = 0;
    int m = 0;
    while (std::scanf("%d %d", &n, &m) == 2) {
        poolSize = 0;
        rngState = 2463534242u;
        Node* root = nullptr;
        for (int value = 1; value <= n; ++value) {
            Node* node = &pool[poolSize++];
            node->value = value;
            node->priority = nextRandom();
            node->size = 1;
            node->reversed = false;
            node->left = nullptr;
            node->right = nullptr;
            root = merge(root, node);
        }
        for (int query = 0; query < m; ++query) {
            int left = 0;
            int right = 0;
            if (std::scanf("%d %d", &left, &right) != 2) return 0;
            Node* prefix = nullptr;
            Node* middle = nullptr;
            Node* suffix = nullptr;
            split(root, left - 1, prefix, middle);
            split(middle, right - left + 1, middle, suffix);
            applyReverse(middle);
            root = merge(prefix, merge(middle, suffix));
        }
        static int output[MAX_NODES];
        int position = 0;
        collect(root, output, position);
        for (int index = 0; index < position; ++index) {
            if (index) std::printf(" ");
            std::printf("%d", output[index]);
        }
        std::printf("\n");
    }
    return 0;
}
