#include <cstdio>
#include <ext/pb_ds/assoc_container.hpp>
#include <ext/pb_ds/tree_policy.hpp>

using namespace std;
using namespace __gnu_pbds;

using ordered_multiset = tree<pair<int, int>, null_type, less<pair<int, int>>,
                              rb_tree_tag, tree_order_statistics_node_update>;

int main() {
    int n, q;
    if (scanf("%d %d", &n, &q) != 2) return 1;
    ordered_multiset values;
    int nextId = 0;
    for (int i = 0; i < n; ++i) {
        int value;
        if (scanf("%d", &value) != 1) return 1;
        values.insert(make_pair(value, nextId++));
    }
    for (int i = 0; i < q; ++i) {
        int type, argument;
        if (scanf("%d %d", &type, &argument) != 2) return 1;
        if (type == 1) {
            long long smaller = static_cast<long long>(
                values.order_of_key(make_pair(argument + 1, -1)));
            values.insert(make_pair(static_cast<int>(argument + smaller), nextId++));
        } else if (type == 2) {
            printf("%d\n", static_cast<int>(
                values.order_of_key(make_pair(argument + 1, -1))));
        } else {
            if (static_cast<long long>(argument) >
                static_cast<long long>(values.size())) {
                printf("invalid\n");
            } else {
                printf("%d\n", values.find_by_order(
                    static_cast<size_t>(argument) - 1)->first);
            }
        }
    }
    return 0;
}
