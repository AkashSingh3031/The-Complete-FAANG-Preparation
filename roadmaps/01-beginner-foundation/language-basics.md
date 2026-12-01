# Language Basics

Pick **one** language and learn it well. Interviewers do not care which one you use; they care that you are fluent in it.

## Choosing a language

| | Python | Java | C++ |
|---|---|---|---|
| Easiest to start | Yes | Medium | Hardest |
| Amount of code per solution | Least | Most | Medium |
| Speed in competitive programming | Slowest | Fast | Fastest |
| Built-in tools for interviews | `list`, `dict`, `set`, `heapq`, `deque` | `ArrayList`, `HashMap`, `HashSet`, `PriorityQueue`, `ArrayDeque` | `vector`, `unordered_map`, `set`, `priority_queue`, `deque` |
| Common trap | Hidden `O(n)` operations (`list.pop(0)`, `x in list`, slicing) | `==` on objects compares references, not values | Undefined behaviour: out-of-bounds access, integer overflow |
| Choose it if | You are new to programming or target data / ML roles | Your college or target companies use it; you want strong OOP practice | You want to do competitive programming |

If you cannot decide, choose Python to learn problem solving and add a second language later.

## What "knowing the basics" means

Work through this list in order. For each item, write a 5-10 line program that uses it.

| # | Concept | You should be able to |
|---|---|---|
| 1 | Variables and types | Explain integer vs floating point, and what happens on integer overflow in your language |
| 2 | Operators | Use integer division and modulo correctly, including with negative numbers |
| 3 | Conditions | Write `if / else if / else` chains without redundant checks |
| 4 | Loops | Convert between `for` and `while`; write a nested loop and say how many times the body runs |
| 5 | Functions | Pass arguments, return values, and explain pass-by-value vs pass-by-reference in your language |
| 6 | Arrays / lists | Create, index, iterate, append; know which operations are `O(1)` and which are `O(n)` |
| 7 | Strings | Iterate characters, build a string efficiently, compare, convert to and from numbers |
| 8 | Hash map and set | Insert, look up, iterate; count frequencies |
| 9 | Sorting with a custom order | Sort by a key or a comparator (for example by length, then alphabetically) |
| 10 | Classes and objects | Define a class with a constructor and methods; this is needed for linked lists and trees |
| 11 | Input and output | Read numbers and lines from standard input and print results |
| 12 | Errors | Read an error message or stack trace and find the failing line |

## The same task in three languages

Count how often each word appears and print the words from most to least frequent (ties in alphabetical order). This single task uses loops, a hash map and custom sorting.

```python
import sys
from collections import Counter

words = sys.stdin.read().split()
counts = Counter(words)
for word, count in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0])):
    print(word, count)
```

```java
import java.util.*;

public class WordCount {
    public static void main(String[] args) {
        Scanner in = new Scanner(System.in);
        Map<String, Integer> counts = new HashMap<>();
        while (in.hasNext()) counts.merge(in.next(), 1, Integer::sum);
        List<Map.Entry<String, Integer>> entries = new ArrayList<>(counts.entrySet());
        entries.sort((a, b) -> !a.getValue().equals(b.getValue())
                ? b.getValue() - a.getValue()
                : a.getKey().compareTo(b.getKey()));
        for (Map.Entry<String, Integer> e : entries) System.out.println(e.getKey() + " " + e.getValue());
    }
}
```

```cpp
#include <algorithm>
#include <iostream>
#include <string>
#include <unordered_map>
#include <utility>
#include <vector>
using namespace std;

int main() {
    unordered_map<string, int> counts;
    string word;
    while (cin >> word) counts[word]++;
    vector<pair<string, int>> entries(counts.begin(), counts.end());
    sort(entries.begin(), entries.end(), [](const auto &a, const auto &b) {
        return a.second != b.second ? a.second > b.second : a.first < b.first;
    });
    for (const auto &e : entries) cout << e.first << " " << e.second << "\n";
    return 0;
}
```

Type one of these out yourself, run it on a paragraph of text, then change it to ignore upper/lower case.

## Traps that cost beginners the most time

| Trap | Language | What to do |
|---|---|---|
| Integer overflow: `int` holds only about +-2.1 billion | C++, Java | Use `long long` / `long` when multiplying or summing large values |
| `a / b` truncates for integers | C++, Java (and `//` in Python floors, which differs for negatives) | Decide whether you want truncation, floor or a real number, then test with a negative input |
| Comparing strings with `==` | Java | Use `.equals()` |
| Mutable default argument `def f(x, items=[])` | Python | Use `items=None` and create the list inside |
| Copy vs reference: `b = a` for a list makes both names point to one list | Python, Java | Copy explicitly (`a.copy()`, `new ArrayList<>(a)`) |
| Reading past the end of an array | C++ | Check index bounds; compile with `-fsanitize=address` while learning |
| Off-by-one in loop bounds | All | Trace the first and the last iteration by hand |

## Where to practise in this repository

- Topic-wise multiple-choice questions: [`content/cs-fundamentals/mcqs`](../../content/cs-fundamentals/mcqs/README.md)
- First programs on arrays: [`content/dsa/foundation/data-structures/01-array`](../../content/dsa/foundation/data-structures/01-array)
- Language tracks solved on HackerRank: [`content/competitive-programming/hackerrank`](../../content/competitive-programming/hackerrank/README.md)
- Language cheat sheets (PDF): [`content/resources/cheat-sheet-by-codewithharry`](../../content/resources/cheat-sheet-by-codewithharry)

Next: [Complexity visual guide](complexity-visual-guide.md).
