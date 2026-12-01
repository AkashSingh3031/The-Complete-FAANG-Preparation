"""
Flagship problem definitions (source of truth for content/dsa/problems/).

Each entry gives the metadata, the layered explanation, the test cases and the
core `solve` function in C++, Python and Java. scripts/gen_problems.py adds the
stdin/stdout driver around `solve`.

inputs: one item per input line -> ints | int | str | strs | lines | matrix | tree | list
output: int | long | bool | str | double | ints | strs | matrix | groups | list
"""

LC = "https://leetcode.com/problems/"

PROBLEMS = [
    # ------------------------------------------------------------------ arrays / hashing
    dict(
        slug="two-sum", title="Two Sum", level="beginner", topics=["array", "hash-map"],
        sheets=["blind-75", "neetcode-150", "striver-sde"], url=LC + "two-sum/",
        time="O(n)", space="O(n)", inputs=["ints", "int"], output="ints",
        io="Line 1: the array `nums` (space-separated). Line 2: `target`. Output: the two indices (0-based), smaller first.",
        statement="Given an array of integers `nums` and an integer `target`, return the indices of the two numbers that add up to `target`. Exactly one valid pair exists and the same element may not be used twice.",
        intuition="Try every pair `(i, j)` with two nested loops and return the first pair whose sum is `target`. This is `O(n^2)`: fine for a few hundred numbers, too slow for 10^5.",
        approach="While scanning left to right, the partner of `nums[i]` must be `target - nums[i]`. Keep a hash map from value to index of everything seen so far; for each element, look its partner up before inserting the element itself. Looking up *before* inserting is what prevents using the same element twice.",
        deeper="- If the array is already sorted, two pointers give `O(1)` extra space.\n- If the same array is queried with many targets, build the map once.\n- When the values are huge or streamed, the map is the memory bottleneck; sorting an index array and using two pointers trades time for space.\n- `nums[i] + nums[j]` can overflow 32-bit integers in C++/Java for large inputs; compute `target - nums[i]` in 64 bits if the constraints allow it.",
        tests=[("2 7 11 15\n9\n", "0 1\n"), ("3 2 4\n6\n", "1 2\n"), ("3 3\n6\n", "0 1\n"), ("-1 -2 -3 -4 -5\n-8\n", "2 4\n"), ("0 4 3 0\n0\n", "0 3\n")],
        cpp="""
vector<int> solve(vector<int> &nums, int target) {
    unordered_map<int, int> seen;  // value -> index
    for (int i = 0; i < (int)nums.size(); i++) {
        auto it = seen.find(target - nums[i]);
        if (it != seen.end()) return {it->second, i};
        seen[nums[i]] = i;
    }
    return {};
}""",
        py="""
def solve(nums, target):
    seen = {}  # value -> index
    for i, x in enumerate(nums):
        if target - x in seen:
            return [seen[target - x], i]
        seen[x] = i
    return []""",
        java="""
static int[] solve(int[] nums, int target) {
    Map<Integer, Integer> seen = new HashMap<>(); // value -> index
    for (int i = 0; i < nums.length; i++) {
        Integer j = seen.get(target - nums[i]);
        if (j != null) return new int[] {j, i};
        seen.put(nums[i], i);
    }
    return new int[0];
}""",
    ),
    dict(
        slug="best-time-to-buy-and-sell-stock", title="Best Time to Buy and Sell Stock", level="beginner",
        topics=["array", "greedy"], sheets=["blind-75", "neetcode-150", "striver-sde", "babbar-450"],
        url=LC + "best-time-to-buy-and-sell-stock/", time="O(n)", space="O(1)", inputs=["ints"], output="int",
        io="Line 1: `prices` (space-separated). Output: the maximum profit.",
        statement="`prices[i]` is the price of a stock on day `i`. Buy on one day and sell on a later day. Return the maximum profit, or `0` if no profit is possible.",
        intuition="For every buy day, try every later sell day and keep the best difference: `O(n^2)`.",
        approach="The best sale on day `i` uses the cheapest price seen on days `0..i-1`. Scan once, tracking the minimum price so far and the best `price - min_so_far`.",
        deeper="- This is the 'maximum difference with order constraint' pattern; it is also Kadane's algorithm on the array of daily differences.\n- Variants: unlimited transactions (sum every positive difference), at most `k` transactions (DP over `k`), cooldown or fee (state machine DP).\n- For a stream of prices, the two running values are all the state you need.",
        tests=[("7 1 5 3 6 4\n", "5\n"), ("7 6 4 3 1\n", "0\n"), ("1 2\n", "1\n"), ("5\n", "0\n"), ("2 4 1\n", "2\n"), ("3 3 3\n", "0\n")],
        cpp="""
int solve(vector<int> &prices) {
    int best = 0, lowest = INT_MAX;
    for (int p : prices) {
        lowest = min(lowest, p);
        best = max(best, p - lowest);
    }
    return best;
}""",
        py="""
def solve(prices):
    best, lowest = 0, float("inf")
    for p in prices:
        lowest = min(lowest, p)
        best = max(best, p - lowest)
    return best""",
        java="""
static int solve(int[] prices) {
    int best = 0, lowest = Integer.MAX_VALUE;
    for (int p : prices) {
        lowest = Math.min(lowest, p);
        best = Math.max(best, p - lowest);
    }
    return best;
}""",
    ),
    dict(
        slug="contains-duplicate", title="Contains Duplicate", level="beginner", topics=["array", "hash-set"],
        sheets=["blind-75", "neetcode-150"], url=LC + "contains-duplicate/", time="O(n)", space="O(n)",
        inputs=["ints"], output="bool",
        io="Line 1: `nums` (may be empty). Output: `true` or `false`.",
        statement="Return `true` if any value appears at least twice in `nums`, and `false` if every element is distinct.",
        intuition="Compare every pair (`O(n^2)`), or sort and compare neighbours (`O(n log n)`, no extra memory if sorting in place).",
        approach="Insert the values into a hash set one by one; the first value that is already present is a duplicate.",
        deeper="- Sorting vs hashing is a time/space trade-off; hashing also has worse constant factors and cache behaviour.\n- If values are bounded (for example `0..n`), a bitmap or in-place index marking gives `O(1)` extra space.\n- For data too large for memory, a Bloom filter answers 'probably seen' and an external sort gives the exact answer.",
        tests=[("1 2 3 1\n", "true\n"), ("1 2 3 4\n", "false\n"), ("\n", "false\n"), ("7\n", "false\n"), ("-1 -1\n", "true\n")],
        cpp="""
bool solve(vector<int> &nums) {
    unordered_set<int> seen;
    for (int x : nums)
        if (!seen.insert(x).second) return true;
    return false;
}""",
        py="""
def solve(nums):
    seen = set()
    for x in nums:
        if x in seen:
            return True
        seen.add(x)
    return False""",
        java="""
static boolean solve(int[] nums) {
    Set<Integer> seen = new HashSet<>();
    for (int x : nums)
        if (!seen.add(x)) return true;
    return false;
}""",
    ),
    dict(
        slug="valid-anagram", title="Valid Anagram", level="beginner", topics=["string", "hash-map"],
        sheets=["blind-75", "neetcode-150"], url=LC + "valid-anagram/", time="O(n)", space="O(1)",
        inputs=["str", "str"], output="bool",
        io="Line 1: `s`. Line 2: `t`. Lowercase English letters. Output: `true` or `false`.",
        statement="Return `true` if `t` is an anagram of `s` (same letters with the same counts, in any order).",
        intuition="Sort both strings and compare them: `O(n log n)`.",
        approach="If the lengths differ the answer is `false`. Otherwise count letters of `s` up and letters of `t` down in one array of 26 counters; the strings are anagrams exactly when every counter ends at zero.",
        deeper="- For Unicode input use a hash map keyed by code point (and decide whether to normalise composed characters first).\n- The 26-counter vector is also a hashable signature: that is the key idea in Group Anagrams.",
        tests=[("anagram\nnagaram\n", "true\n"), ("rat\ncar\n", "false\n"), ("a\na\n", "true\n"), ("ab\na\n", "false\n"), ("aacc\nccac\n", "false\n")],
        cpp="""
bool solve(const string &s, const string &t) {
    if (s.size() != t.size()) return false;
    int count[26] = {0};
    for (size_t i = 0; i < s.size(); i++) {
        count[s[i] - 'a']++;
        count[t[i] - 'a']--;
    }
    for (int c : count)
        if (c != 0) return false;
    return true;
}""",
        py="""
def solve(s, t):
    if len(s) != len(t):
        return False
    count = [0] * 26
    for a, b in zip(s, t):
        count[ord(a) - 97] += 1
        count[ord(b) - 97] -= 1
    return not any(count)""",
        java="""
static boolean solve(String s, String t) {
    if (s.length() != t.length()) return false;
    int[] count = new int[26];
    for (int i = 0; i < s.length(); i++) {
        count[s.charAt(i) - 'a']++;
        count[t.charAt(i) - 'a']--;
    }
    for (int c : count)
        if (c != 0) return false;
    return true;
}""",
    ),
    dict(
        slug="valid-parentheses", title="Valid Parentheses", level="beginner", topics=["string", "stack"],
        sheets=["blind-75", "neetcode-150", "striver-sde", "babbar-450"], url=LC + "valid-parentheses/",
        time="O(n)", space="O(n)", inputs=["str"], output="bool",
        io="Line 1: a string of the characters `()[]{}` (may be empty). Output: `true` or `false`.",
        statement="A string of brackets is valid if every opening bracket is closed by the same type of bracket in the correct order. Decide whether the input is valid.",
        intuition="Repeatedly delete adjacent pairs `()`, `[]`, `{}` until nothing changes; the string is valid if it becomes empty. That is `O(n^2)`.",
        approach="The most recently opened bracket must be the first one closed: a stack. Push every opening bracket; on a closing bracket the stack must be non-empty and its top must be the matching opener. At the end the stack must be empty.",
        deeper="- With a single bracket type a counter is enough; the stack is needed only because types can interleave.\n- Related: minimum removals to make valid, longest valid parentheses (DP or stack of indices), generating all valid strings (backtracking).",
        tests=[("()\n", "true\n"), ("()[]{}\n", "true\n"), ("(]\n", "false\n"), ("([)]\n", "false\n"), ("{[]}\n", "true\n"), ("\n", "true\n"), ("((\n", "false\n"), ("]\n", "false\n")],
        cpp="""
bool solve(const string &s) {
    stack<char> open;
    for (char c : s) {
        if (c == '(' || c == '[' || c == '{') {
            open.push(c);
        } else {
            if (open.empty()) return false;
            char o = open.top();
            open.pop();
            if ((c == ')' && o != '(') || (c == ']' && o != '[') || (c == '}' && o != '{')) return false;
        }
    }
    return open.empty();
}""",
        py="""
def solve(s):
    pairs = {")": "(", "]": "[", "}": "{"}
    stack = []
    for c in s:
        if c in pairs:
            if not stack or stack.pop() != pairs[c]:
                return False
        else:
            stack.append(c)
    return not stack""",
        java="""
static boolean solve(String s) {
    Deque<Character> open = new ArrayDeque<>();
    for (char c : s.toCharArray()) {
        if (c == '(' || c == '[' || c == '{') {
            open.push(c);
        } else {
            if (open.isEmpty()) return false;
            char o = open.pop();
            if ((c == ')' && o != '(') || (c == ']' && o != '[') || (c == '}' && o != '{')) return false;
        }
    }
    return open.isEmpty();
}""",
    ),
    dict(
        slug="maximum-subarray", title="Maximum Subarray (Kadane's Algorithm)", level="beginner",
        topics=["array", "dynamic-programming"], sheets=["blind-75", "neetcode-150", "striver-sde", "babbar-450"],
        url=LC + "maximum-subarray/", time="O(n)", space="O(1)", inputs=["ints"], output="long",
        io="Line 1: `nums` (at least one number). Output: the largest sum of a non-empty contiguous subarray.",
        statement="Find the contiguous non-empty subarray with the largest sum and return that sum.",
        intuition="Compute the sum of every subarray `nums[i..j]` with two loops (extend `j` and keep a running sum): `O(n^2)`.",
        approach="Let `cur` be the best sum of a subarray that ends exactly at the current element. Either extend the previous subarray or start fresh: `cur = max(x, cur + x)`. The answer is the largest `cur` seen. Initialise with the first element, not `0`, so that an all-negative array returns its largest element.",
        deeper="- To return the subarray itself, remember where the current run started and update the best `(start, end)` when the best sum improves.\n- Divide and conquer gives `O(n log n)` and generalises to a segment tree that answers range maximum-subarray queries with updates.\n- Sums can exceed 32 bits; the reference solutions accumulate in 64 bits.",
        tests=[("-2 1 -3 4 -1 2 1 -5 4\n", "6\n"), ("1\n", "1\n"), ("5 4 -1 7 8\n", "23\n"), ("-3 -1 -2\n", "-1\n"), ("0 0\n", "0\n"), ("2000000000 2000000000\n", "4000000000\n")],
        cpp="""
long long solve(vector<int> &nums) {
    long long cur = nums[0], best = nums[0];
    for (size_t i = 1; i < nums.size(); i++) {
        cur = max<long long>(nums[i], cur + nums[i]);
        best = max(best, cur);
    }
    return best;
}""",
        py="""
def solve(nums):
    cur = best = nums[0]
    for x in nums[1:]:
        cur = max(x, cur + x)
        best = max(best, cur)
    return best""",
        java="""
static long solve(int[] nums) {
    long cur = nums[0], best = nums[0];
    for (int i = 1; i < nums.length; i++) {
        cur = Math.max(nums[i], cur + nums[i]);
        best = Math.max(best, cur);
    }
    return best;
}""",
    ),
    dict(
        slug="product-of-array-except-self", title="Product of Array Except Self", level="intermediate",
        topics=["array", "prefix-sum"], sheets=["blind-75", "neetcode-150"], url=LC + "product-of-array-except-self/",
        time="O(n)", space="O(1) extra", inputs=["ints"], output="ints",
        io="Line 1: `nums`. Output: the result array.",
        statement="Return an array `answer` where `answer[i]` is the product of all elements of `nums` except `nums[i]`. Do it in `O(n)` without using division.",
        intuition="For each index multiply all the other elements: `O(n^2)`. Dividing the total product by `nums[i]` is tempting but breaks when the array contains a zero (and division is forbidden).",
        approach="`answer[i]` = (product of everything left of `i`) x (product of everything right of `i`). First pass: fill `answer[i]` with the prefix product. Second pass from the right: multiply by a running suffix product. The output array doubles as the prefix array, so no extra arrays are needed.",
        deeper="- The same prefix/suffix decomposition answers 'aggregate of everything except me' for any associative operation (gcd, min, xor).\n- With zeros: one zero makes every entry `0` except at that index; two or more zeros make the whole answer `0`. The prefix/suffix method handles this without special cases.",
        tests=[("1 2 3 4\n", "24 12 8 6\n"), ("-1 1 0 -3 3\n", "0 0 9 0 0\n"), ("2 3\n", "3 2\n"), ("0 0\n", "0 0\n"), ("5 1 1\n", "1 5 5\n")],
        cpp="""
vector<int> solve(vector<int> &nums) {
    int n = nums.size();
    vector<int> ans(n, 1);
    for (int i = 1; i < n; i++) ans[i] = ans[i - 1] * nums[i - 1];  // prefix products
    int suffix = 1;
    for (int i = n - 1; i >= 0; i--) {
        ans[i] *= suffix;
        suffix *= nums[i];
    }
    return ans;
}""",
        py="""
def solve(nums):
    n = len(nums)
    ans = [1] * n
    for i in range(1, n):  # prefix products
        ans[i] = ans[i - 1] * nums[i - 1]
    suffix = 1
    for i in range(n - 1, -1, -1):
        ans[i] *= suffix
        suffix *= nums[i]
    return ans""",
        java="""
static int[] solve(int[] nums) {
    int n = nums.length;
    int[] ans = new int[n];
    ans[0] = 1;
    for (int i = 1; i < n; i++) ans[i] = ans[i - 1] * nums[i - 1]; // prefix products
    int suffix = 1;
    for (int i = n - 1; i >= 0; i--) {
        ans[i] *= suffix;
        suffix *= nums[i];
    }
    return ans;
}""",
    ),
    dict(
        slug="sort-colors", title="Sort Colors (Dutch National Flag)", level="beginner", topics=["array", "two-pointers"],
        sheets=["neetcode-150", "striver-sde", "babbar-450"], url=LC + "sort-colors/", time="O(n)", space="O(1)",
        inputs=["ints"], output="ints",
        io="Line 1: an array containing only `0`, `1` and `2`. Output: the sorted array.",
        statement="Sort an array of 0s, 1s and 2s in place, in one pass, without using a library sort.",
        intuition="Count how many 0s, 1s and 2s there are, then overwrite the array (two passes).",
        approach="Maintain three regions with pointers `low`, `mid`, `high`: everything before `low` is 0, between `low` and `mid` is 1, after `high` is 2, and `mid..high` is unknown. Look at `nums[mid]`: a 0 is swapped to `low` (advance both), a 1 stays (advance `mid`), a 2 is swapped to `high` (shrink `high` but do **not** advance `mid`, because the swapped-in value is still unknown).",
        deeper="- This is the 3-way partition used by quicksort to handle many equal keys efficiently.\n- It generalises to partitioning around any pivot value, and to `k` colours with counting sort.",
        tests=[("2 0 2 1 1 0\n", "0 0 1 1 2 2\n"), ("2 0 1\n", "0 1 2\n"), ("0\n", "0\n"), ("1 1 1\n", "1 1 1\n"), ("2 2 0 0\n", "0 0 2 2\n"), ("1 2 0\n", "0 1 2\n")],
        cpp="""
vector<int> solve(vector<int> &nums) {
    int low = 0, mid = 0, high = (int)nums.size() - 1;
    while (mid <= high) {
        if (nums[mid] == 0) swap(nums[low++], nums[mid++]);
        else if (nums[mid] == 1) mid++;
        else swap(nums[mid], nums[high--]);
    }
    return nums;
}""",
        py="""
def solve(nums):
    low, mid, high = 0, 0, len(nums) - 1
    while mid <= high:
        if nums[mid] == 0:
            nums[low], nums[mid] = nums[mid], nums[low]
            low += 1
            mid += 1
        elif nums[mid] == 1:
            mid += 1
        else:
            nums[mid], nums[high] = nums[high], nums[mid]
            high -= 1
    return nums""",
        java="""
static int[] solve(int[] nums) {
    int low = 0, mid = 0, high = nums.length - 1;
    while (mid <= high) {
        if (nums[mid] == 0) {
            int t = nums[low]; nums[low++] = nums[mid]; nums[mid++] = t;
        } else if (nums[mid] == 1) {
            mid++;
        } else {
            int t = nums[mid]; nums[mid] = nums[high]; nums[high--] = t;
        }
    }
    return nums;
}""",
    ),
    dict(
        slug="group-anagrams", title="Group Anagrams", level="intermediate", topics=["string", "hash-map", "sorting"],
        sheets=["blind-75", "neetcode-150"], url=LC + "group-anagrams/", time="O(n * k log k)", space="O(n * k)",
        inputs=["strs"], output="groups",
        io="Line 1: the words (space-separated, lowercase). Output: one group per line. Words inside a group are sorted, and groups are sorted by their first word, so the output is unique.",
        statement="Group the given words so that words which are anagrams of each other are together.",
        intuition="Compare every pair of words with an anagram check and merge them into groups: `O(n^2 * k)`.",
        approach="All anagrams share the same sorted spelling. Use the sorted word as a hash-map key and append each word to its key's list.",
        deeper="- A 26-count tuple as the key removes the `log k` factor (`O(n * k)`).\n- At scale this is a group-by-key job: the signature is the shuffle key in MapReduce/Spark.\n- LeetCode accepts any order; this repository fixes an order so that the tests are deterministic.",
        tests=[("eat tea tan ate nat bat\n", "ate eat tea\nbat\nnat tan\n"), ("a\n", "a\n"), ("ab ba abc\n", "ab ba\nabc\n"), ("x y x\n", "x x\ny\n"), ("listen silent enlist google\n", "enlist listen silent\ngoogle\n")],
        cpp="""
vector<vector<string>> solve(vector<string> &words) {
    unordered_map<string, vector<string>> groups;
    for (const string &w : words) {
        string key = w;
        sort(key.begin(), key.end());
        groups[key].push_back(w);
    }
    vector<vector<string>> ans;
    for (auto &kv : groups) {
        sort(kv.second.begin(), kv.second.end());
        ans.push_back(kv.second);
    }
    sort(ans.begin(), ans.end());  // canonical order for testing
    return ans;
}""",
        py="""
def solve(words):
    groups = {}
    for w in words:
        groups.setdefault("".join(sorted(w)), []).append(w)
    return sorted(sorted(g) for g in groups.values())  # canonical order for testing""",
        java="""
static List<List<String>> solve(String[] words) {
    Map<String, List<String>> groups = new HashMap<>();
    for (String w : words) {
        char[] chars = w.toCharArray();
        Arrays.sort(chars);
        groups.computeIfAbsent(new String(chars), k -> new ArrayList<>()).add(w);
    }
    List<List<String>> ans = new ArrayList<>(groups.values());
    for (List<String> g : ans) Collections.sort(g);
    ans.sort((a, b) -> a.get(0).compareTo(b.get(0))); // canonical order for testing
    return ans;
}""",
    ),
    dict(
        slug="top-k-frequent-elements", title="Top K Frequent Elements", level="intermediate",
        topics=["array", "hash-map", "bucket-sort", "heap"], sheets=["blind-75", "neetcode-150"],
        url=LC + "top-k-frequent-elements/", time="O(n)", space="O(n)", inputs=["ints", "int"], output="ints",
        io="Line 1: `nums`. Line 2: `k`. Output: the `k` most frequent values in ascending order (the tests have a unique answer).",
        statement="Return the `k` most frequent elements of `nums`. The answer is guaranteed to be unique.",
        intuition="Count each value with a hash map, sort the distinct values by count and take the first `k`: `O(n log n)`.",
        approach="A count can only be between 1 and `n`, so bucket the values by count: `bucket[c]` holds every value that appears `c` times. Walk the buckets from `n` down to 1 and collect values until `k` are found. No comparison sort is needed, so the whole thing is `O(n)`.",
        deeper="- A min-heap of size `k` gives `O(n log k)` and works on a stream.\n- Quickselect on the counts is `O(n)` average with `O(1)` extra space beyond the map.\n- For unbounded streams with limited memory, Count-Min Sketch plus a heap gives approximate heavy hitters.",
        tests=[("1 1 1 2 2 3\n2\n", "1 2\n"), ("1\n1\n", "1\n"), ("4 4 4 6 6 5 5 5 5\n1\n", "5\n"), ("-1 -1 2 2 2 3\n2\n", "-1 2\n"), ("7 7 8 8 8 9 9 9 9\n3\n", "7 8 9\n")],
        cpp="""
vector<int> solve(vector<int> &nums, int k) {
    unordered_map<int, int> count;
    for (int x : nums) count[x]++;
    vector<vector<int>> bucket(nums.size() + 1);  // bucket[c] = values that occur c times
    for (auto &kv : count) bucket[kv.second].push_back(kv.first);
    vector<int> ans;
    for (int c = nums.size(); c >= 1 && (int)ans.size() < k; c--)
        for (int v : bucket[c])
            if ((int)ans.size() < k) ans.push_back(v);
    sort(ans.begin(), ans.end());  // canonical order for testing
    return ans;
}""",
        py="""
def solve(nums, k):
    count = {}
    for x in nums:
        count[x] = count.get(x, 0) + 1
    bucket = [[] for _ in range(len(nums) + 1)]  # bucket[c] = values that occur c times
    for value, c in count.items():
        bucket[c].append(value)
    ans = []
    for c in range(len(nums), 0, -1):
        for value in bucket[c]:
            if len(ans) < k:
                ans.append(value)
    return sorted(ans)  # canonical order for testing""",
        java="""
static int[] solve(int[] nums, int k) {
    Map<Integer, Integer> count = new HashMap<>();
    for (int x : nums) count.merge(x, 1, Integer::sum);
    List<List<Integer>> bucket = new ArrayList<>(); // bucket.get(c) = values that occur c times
    for (int i = 0; i <= nums.length; i++) bucket.add(new ArrayList<>());
    for (Map.Entry<Integer, Integer> e : count.entrySet()) bucket.get(e.getValue()).add(e.getKey());
    List<Integer> picked = new ArrayList<>();
    for (int c = nums.length; c >= 1 && picked.size() < k; c--)
        for (int v : bucket.get(c))
            if (picked.size() < k) picked.add(v);
    Collections.sort(picked); // canonical order for testing
    int[] ans = new int[picked.size()];
    for (int i = 0; i < ans.length; i++) ans[i] = picked.get(i);
    return ans;
}""",
    ),
    # ------------------------------------------------------------------ binary search
    dict(
        slug="binary-search", title="Binary Search", level="beginner", topics=["array", "binary-search"],
        sheets=["neetcode-150"], url=LC + "binary-search/", time="O(log n)", space="O(1)",
        inputs=["ints", "int"], output="int",
        io="Line 1: `nums`, sorted ascending with distinct values (may be empty). Line 2: `target`. Output: its index, or `-1`.",
        statement="Given a sorted array of distinct integers and a target, return the index of the target or `-1` if it is absent. The algorithm must run in `O(log n)`.",
        intuition="Scan every element (`O(n)`). That ignores the fact that the array is sorted.",
        approach="Keep an inclusive range `[lo, hi]` that must contain the target if it exists. Compare the middle element: equal means found; smaller means the target is to the right (`lo = mid + 1`); larger means it is to the left (`hi = mid - 1`). Two details: the loop runs while `lo <= hi` (a one-element range still needs checking), and the middle is `lo + (hi - lo) / 2` to avoid integer overflow.",
        deeper="- The same loop with a different invariant finds the first position `>= target` (lower bound), which is what most real uses need (insert position, counting occurrences, range queries).\n- Binary search works on any monotonic predicate, not just arrays: 'binary search on the answer' (Koko eating bananas, ship capacity, aggressive cows).\n- On disk or over the network, B-trees and interpolation/exponential search reduce the number of expensive probes.",
        tests=[("-1 0 3 5 9 12\n9\n", "4\n"), ("-1 0 3 5 9 12\n2\n", "-1\n"), ("5\n5\n", "0\n"), ("5\n-5\n", "-1\n"), ("\n1\n", "-1\n"), ("1 3\n3\n", "1\n"), ("1 3\n1\n", "0\n")],
        cpp="""
int solve(vector<int> &nums, int target) {
    int lo = 0, hi = (int)nums.size() - 1;
    while (lo <= hi) {
        int mid = lo + (hi - lo) / 2;
        if (nums[mid] == target) return mid;
        if (nums[mid] < target) lo = mid + 1;
        else hi = mid - 1;
    }
    return -1;
}""",
        py="""
def solve(nums, target):
    lo, hi = 0, len(nums) - 1
    while lo <= hi:
        mid = lo + (hi - lo) // 2
        if nums[mid] == target:
            return mid
        if nums[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1""",
        java="""
static int solve(int[] nums, int target) {
    int lo = 0, hi = nums.length - 1;
    while (lo <= hi) {
        int mid = lo + (hi - lo) / 2;
        if (nums[mid] == target) return mid;
        if (nums[mid] < target) lo = mid + 1;
        else hi = mid - 1;
    }
    return -1;
}""",
    ),
    dict(
        slug="search-in-rotated-sorted-array", title="Search in Rotated Sorted Array", level="intermediate",
        topics=["array", "binary-search"], sheets=["blind-75", "neetcode-150", "striver-sde", "babbar-450"],
        url=LC + "search-in-rotated-sorted-array/", time="O(log n)", space="O(1)", inputs=["ints", "int"], output="int",
        io="Line 1: `nums` (a sorted array of distinct values rotated at an unknown pivot). Line 2: `target`. Output: its index or `-1`.",
        statement="A sorted array of distinct integers has been rotated (for example `[0,1,2,4,5,6,7]` -> `[4,5,6,7,0,1,2]`). Find the index of `target` in `O(log n)`, or return `-1`.",
        intuition="Linear scan is `O(n)`. Alternatively find the pivot first and run two ordinary binary searches.",
        approach="Cut the range at `mid`: at least one of the two halves is always sorted. If `nums[lo] <= nums[mid]` the left half is sorted, so check whether the target lies inside `[nums[lo], nums[mid])`; if it does search left, otherwise search right. Mirror the logic when the right half is the sorted one.",
        deeper="- With duplicates (`nums[lo] == nums[mid] == nums[hi]`) you cannot tell which half is sorted; shrinking both ends by one handles it but the worst case becomes `O(n)`.\n- The `<=` in `nums[lo] <= nums[mid]` matters for two-element ranges where `lo == mid`.",
        tests=[("4 5 6 7 0 1 2\n0\n", "4\n"), ("4 5 6 7 0 1 2\n3\n", "-1\n"), ("1\n0\n", "-1\n"), ("1\n1\n", "0\n"), ("3 1\n1\n", "1\n"), ("5 1 3\n5\n", "0\n"), ("1 2 3 4 5\n4\n", "3\n")],
        cpp="""
int solve(vector<int> &nums, int target) {
    int lo = 0, hi = (int)nums.size() - 1;
    while (lo <= hi) {
        int mid = lo + (hi - lo) / 2;
        if (nums[mid] == target) return mid;
        if (nums[lo] <= nums[mid]) {  // left half is sorted
            if (nums[lo] <= target && target < nums[mid]) hi = mid - 1;
            else lo = mid + 1;
        } else {  // right half is sorted
            if (nums[mid] < target && target <= nums[hi]) lo = mid + 1;
            else hi = mid - 1;
        }
    }
    return -1;
}""",
        py="""
def solve(nums, target):
    lo, hi = 0, len(nums) - 1
    while lo <= hi:
        mid = lo + (hi - lo) // 2
        if nums[mid] == target:
            return mid
        if nums[lo] <= nums[mid]:  # left half is sorted
            if nums[lo] <= target < nums[mid]:
                hi = mid - 1
            else:
                lo = mid + 1
        else:  # right half is sorted
            if nums[mid] < target <= nums[hi]:
                lo = mid + 1
            else:
                hi = mid - 1
    return -1""",
        java="""
static int solve(int[] nums, int target) {
    int lo = 0, hi = nums.length - 1;
    while (lo <= hi) {
        int mid = lo + (hi - lo) / 2;
        if (nums[mid] == target) return mid;
        if (nums[lo] <= nums[mid]) { // left half is sorted
            if (nums[lo] <= target && target < nums[mid]) hi = mid - 1;
            else lo = mid + 1;
        } else { // right half is sorted
            if (nums[mid] < target && target <= nums[hi]) lo = mid + 1;
            else hi = mid - 1;
        }
    }
    return -1;
}""",
    ),
    dict(
        slug="find-minimum-in-rotated-sorted-array", title="Find Minimum in Rotated Sorted Array", level="intermediate",
        topics=["array", "binary-search"], sheets=["blind-75", "neetcode-150"],
        url=LC + "find-minimum-in-rotated-sorted-array/", time="O(log n)", space="O(1)", inputs=["ints"], output="int",
        io="Line 1: `nums` (sorted, distinct, rotated between 0 and n-1 times). Output: the minimum element.",
        statement="Find the minimum element of a rotated sorted array of distinct integers in `O(log n)`.",
        intuition="Scan for the smallest element: `O(n)`.",
        approach="Compare the middle element with the **rightmost** element of the range. If `nums[mid] > nums[hi]`, the minimum is strictly to the right of `mid` (`lo = mid + 1`). Otherwise `mid` could itself be the minimum, so keep it (`hi = mid`). The loop stops when `lo == hi`, which is the answer.",
        deeper="- Comparing with `nums[lo]` instead does not work on an array that is not rotated at all; comparing with `nums[hi]` handles that case naturally.\n- With duplicates, when `nums[mid] == nums[hi]` do `hi--`; worst case `O(n)`.\n- The index found is the rotation count, which lets you map any index back to the sorted order.",
        tests=[("3 4 5 1 2\n", "1\n"), ("4 5 6 7 0 1 2\n", "0\n"), ("11 13 15 17\n", "11\n"), ("2 1\n", "1\n"), ("1\n", "1\n"), ("5 1 2 3 4\n", "1\n")],
        cpp="""
int solve(vector<int> &nums) {
    int lo = 0, hi = (int)nums.size() - 1;
    while (lo < hi) {
        int mid = lo + (hi - lo) / 2;
        if (nums[mid] > nums[hi]) lo = mid + 1;  // minimum is to the right of mid
        else hi = mid;                           // mid may be the minimum
    }
    return nums[lo];
}""",
        py="""
def solve(nums):
    lo, hi = 0, len(nums) - 1
    while lo < hi:
        mid = lo + (hi - lo) // 2
        if nums[mid] > nums[hi]:  # minimum is to the right of mid
            lo = mid + 1
        else:  # mid may be the minimum
            hi = mid
    return nums[lo]""",
        java="""
static int solve(int[] nums) {
    int lo = 0, hi = nums.length - 1;
    while (lo < hi) {
        int mid = lo + (hi - lo) / 2;
        if (nums[mid] > nums[hi]) lo = mid + 1; // minimum is to the right of mid
        else hi = mid;                          // mid may be the minimum
    }
    return nums[lo];
}""",
    ),
    # ------------------------------------------------------------------ two pointers / sliding window
    dict(
        slug="three-sum", title="3Sum", level="intermediate", topics=["array", "two-pointers", "sorting"],
        sheets=["blind-75", "neetcode-150", "striver-sde", "babbar-450"], url=LC + "3sum/", time="O(n^2)", space="O(1) extra",
        inputs=["ints"], output="matrix",
        io="Line 1: `nums`. Output: one triplet per line, each in ascending order, triplets in lexicographic order. No output lines if there is none.",
        statement="Return all unique triplets `[a, b, c]` from `nums` with `a + b + c = 0`. The result must not contain duplicate triplets.",
        intuition="Three nested loops over all triples, with a set to remove duplicates: `O(n^3)`.",
        approach="Sort the array. Fix the smallest element `nums[i]`, then find pairs in the remainder that sum to `-nums[i]` with two pointers moving inward. Skip equal neighbours for `i` and, after recording a triplet, for both pointers; that removes duplicates without a set. Stop early once `nums[i] > 0`.",
        deeper="- Fixing one element reduces k-Sum to (k-1)-Sum; the base case is the two-pointer 2-Sum, giving `O(n^(k-1))`.\n- 3Sum is believed to need about `n^2` time in general; many geometry problems are '3SUM-hard'.\n- Use 64-bit sums if values can approach the 32-bit limit.",
        tests=[("-1 0 1 2 -1 -4\n", "-1 -1 2\n-1 0 1\n"), ("0 1 1\n", ""), ("0 0 0\n", "0 0 0\n"), ("0 0 0 0\n", "0 0 0\n"), ("-2 0 1 1 2\n", "-2 0 2\n-2 1 1\n"), ("1 2\n", "")],
        cpp="""
vector<vector<int>> solve(vector<int> &nums) {
    sort(nums.begin(), nums.end());
    vector<vector<int>> ans;
    int n = nums.size();
    for (int i = 0; i + 2 < n && nums[i] <= 0; i++) {
        if (i > 0 && nums[i] == nums[i - 1]) continue;  // skip duplicate first element
        int lo = i + 1, hi = n - 1;
        while (lo < hi) {
            long long sum = (long long)nums[i] + nums[lo] + nums[hi];
            if (sum < 0) lo++;
            else if (sum > 0) hi--;
            else {
                ans.push_back({nums[i], nums[lo], nums[hi]});
                lo++;
                hi--;
                while (lo < hi && nums[lo] == nums[lo - 1]) lo++;
                while (lo < hi && nums[hi] == nums[hi + 1]) hi--;
            }
        }
    }
    return ans;
}""",
        py="""
def solve(nums):
    nums.sort()
    ans = []
    n = len(nums)
    for i in range(n - 2):
        if nums[i] > 0:
            break
        if i > 0 and nums[i] == nums[i - 1]:  # skip duplicate first element
            continue
        lo, hi = i + 1, n - 1
        while lo < hi:
            total = nums[i] + nums[lo] + nums[hi]
            if total < 0:
                lo += 1
            elif total > 0:
                hi -= 1
            else:
                ans.append([nums[i], nums[lo], nums[hi]])
                lo += 1
                hi -= 1
                while lo < hi and nums[lo] == nums[lo - 1]:
                    lo += 1
                while lo < hi and nums[hi] == nums[hi + 1]:
                    hi -= 1
    return ans""",
        java="""
static int[][] solve(int[] nums) {
    Arrays.sort(nums);
    List<int[]> ans = new ArrayList<>();
    int n = nums.length;
    for (int i = 0; i + 2 < n && nums[i] <= 0; i++) {
        if (i > 0 && nums[i] == nums[i - 1]) continue; // skip duplicate first element
        int lo = i + 1, hi = n - 1;
        while (lo < hi) {
            long sum = (long) nums[i] + nums[lo] + nums[hi];
            if (sum < 0) lo++;
            else if (sum > 0) hi--;
            else {
                ans.add(new int[] {nums[i], nums[lo], nums[hi]});
                lo++;
                hi--;
                while (lo < hi && nums[lo] == nums[lo - 1]) lo++;
                while (lo < hi && nums[hi] == nums[hi + 1]) hi--;
            }
        }
    }
    return ans.toArray(new int[0][]);
}""",
    ),
    dict(
        slug="container-with-most-water", title="Container With Most Water", level="intermediate",
        topics=["array", "two-pointers", "greedy"], sheets=["blind-75", "neetcode-150"],
        url=LC + "container-with-most-water/", time="O(n)", space="O(1)", inputs=["ints"], output="long",
        io="Line 1: `height`. Output: the maximum area.",
        statement="`height[i]` is the height of a vertical line at position `i`. Choose two lines that, together with the x-axis, hold the most water and return that area (`width x min(height)`).",
        intuition="Try every pair of lines: `O(n^2)`.",
        approach="Start with the widest container (first and last line). The area is limited by the shorter line; moving the taller line inward can only reduce the width without raising the limit, so it can never help. Therefore always move the pointer at the **shorter** line inward, tracking the best area.",
        deeper="- Proof sketch: when the shorter line is at `i`, every container `(i, k)` with `k < j` has width smaller and height at most `height[i]`, so `(i, j)` is the best container that uses `i` and `i` can be discarded.\n- Do not confuse with Trapping Rain Water, where every bar holds water above it.",
        tests=[("1 8 6 2 5 4 8 3 7\n", "49\n"), ("1 1\n", "1\n"), ("4 3 2 1 4\n", "16\n"), ("1 2 1\n", "2\n"), ("0 0\n", "0\n"), ("2 3 4 5 18 17 6\n", "17\n")],
        cpp="""
long long solve(vector<int> &height) {
    int lo = 0, hi = (int)height.size() - 1;
    long long best = 0;
    while (lo < hi) {
        best = max(best, (long long)(hi - lo) * min(height[lo], height[hi]));
        if (height[lo] < height[hi]) lo++;  // the shorter line limits the area
        else hi--;
    }
    return best;
}""",
        py="""
def solve(height):
    lo, hi = 0, len(height) - 1
    best = 0
    while lo < hi:
        best = max(best, (hi - lo) * min(height[lo], height[hi]))
        if height[lo] < height[hi]:  # the shorter line limits the area
            lo += 1
        else:
            hi -= 1
    return best""",
        java="""
static long solve(int[] height) {
    int lo = 0, hi = height.length - 1;
    long best = 0;
    while (lo < hi) {
        best = Math.max(best, (long) (hi - lo) * Math.min(height[lo], height[hi]));
        if (height[lo] < height[hi]) lo++; // the shorter line limits the area
        else hi--;
    }
    return best;
}""",
    ),
    dict(
        slug="longest-substring-without-repeating-characters", title="Longest Substring Without Repeating Characters",
        level="intermediate", topics=["string", "sliding-window", "hash-map"], sheets=["blind-75", "neetcode-150", "striver-sde"],
        url=LC + "longest-substring-without-repeating-characters/", time="O(n)", space="O(min(n, alphabet))",
        inputs=["str"], output="int",
        io="Line 1: `s` (may be empty; may contain spaces). Output: the length.",
        statement="Return the length of the longest substring of `s` in which no character repeats.",
        intuition="Check every substring for duplicates: `O(n^3)`, or `O(n^2)` by extending from each start until a repeat.",
        approach="Slide a window `[left, right]` that never contains a repeat. Store the last index of each character. When `s[right]` was last seen at an index inside the window, jump `left` to one past that index. The `max` in `left = max(left, last + 1)` matters: an old occurrence that is already outside the window must not move `left` backwards.",
        deeper="- The 'shrink until valid' window with a set is also `O(n)` (each character enters and leaves once) and generalises to 'at most k distinct characters'.\n- For ASCII input a fixed 128/256-entry array is faster than a hash map.",
        tests=[("abcabcbb\n", "3\n"), ("bbbbb\n", "1\n"), ("pwwkew\n", "3\n"), ("\n", "0\n"), ("abba\n", "2\n"), ("a b a\n", "3\n"), ("dvdf\n", "3\n")],
        cpp="""
int solve(const string &s) {
    unordered_map<char, int> last;  // character -> last index seen
    int best = 0, left = 0;
    for (int right = 0; right < (int)s.size(); right++) {
        auto it = last.find(s[right]);
        if (it != last.end()) left = max(left, it->second + 1);
        last[s[right]] = right;
        best = max(best, right - left + 1);
    }
    return best;
}""",
        py="""
def solve(s):
    last = {}  # character -> last index seen
    best = left = 0
    for right, ch in enumerate(s):
        if ch in last:
            left = max(left, last[ch] + 1)
        last[ch] = right
        best = max(best, right - left + 1)
    return best""",
        java="""
static int solve(String s) {
    Map<Character, Integer> last = new HashMap<>(); // character -> last index seen
    int best = 0, left = 0;
    for (int right = 0; right < s.length(); right++) {
        Integer prev = last.get(s.charAt(right));
        if (prev != null) left = Math.max(left, prev + 1);
        last.put(s.charAt(right), right);
        best = Math.max(best, right - left + 1);
    }
    return best;
}""",
    ),
    dict(
        slug="trapping-rain-water", title="Trapping Rain Water", level="experienced", topics=["array", "two-pointers", "stack"],
        sheets=["neetcode-150", "striver-sde", "babbar-450"], url=LC + "trapping-rain-water/", time="O(n)", space="O(1)",
        inputs=["ints"], output="long",
        io="Line 1: `height` (may be empty). Output: total units of trapped water.",
        statement="Given an elevation map where each bar has width 1, compute how much water it traps after raining.",
        intuition="Water above bar `i` is `min(tallest bar to its left, tallest bar to its right) - height[i]` (never negative). Recomputing both maxima for every bar is `O(n^2)`; precomputing prefix and suffix maxima makes it `O(n)` time with `O(n)` space.",
        approach="Use two pointers and two running maxima. If `height[lo] < height[hi]`, then the right side is guaranteed to have a wall at least as tall as `height[lo]`, so the water above `lo` depends only on `left_max`: add `left_max - height[lo]` and advance `lo`. Otherwise do the symmetric step for `hi`. This removes the two extra arrays.",
        deeper="- A monotonic stack computes the same total layer by layer (horizontal slabs) and extends to related problems like Largest Rectangle in Histogram.\n- The 2-D version (Trapping Rain Water II) needs a min-heap flood fill from the border.\n- Totals can exceed 32 bits for large inputs; the solutions accumulate in 64 bits.",
        tests=[("0 1 0 2 1 0 1 3 2 1 2 1\n", "6\n"), ("4 2 0 3 2 5\n", "9\n"), ("\n", "0\n"), ("3\n", "0\n"), ("1 2 3 4\n", "0\n"), ("5 0 5\n", "5\n"), ("2 0 2 0 2\n", "4\n")],
        cpp="""
long long solve(vector<int> &height) {
    int lo = 0, hi = (int)height.size() - 1;
    int leftMax = 0, rightMax = 0;
    long long water = 0;
    while (lo < hi) {
        if (height[lo] < height[hi]) {
            leftMax = max(leftMax, height[lo]);
            water += leftMax - height[lo++];
        } else {
            rightMax = max(rightMax, height[hi]);
            water += rightMax - height[hi--];
        }
    }
    return water;
}""",
        py="""
def solve(height):
    lo, hi = 0, len(height) - 1
    left_max = right_max = water = 0
    while lo < hi:
        if height[lo] < height[hi]:
            left_max = max(left_max, height[lo])
            water += left_max - height[lo]
            lo += 1
        else:
            right_max = max(right_max, height[hi])
            water += right_max - height[hi]
            hi -= 1
    return water""",
        java="""
static long solve(int[] height) {
    int lo = 0, hi = height.length - 1;
    int leftMax = 0, rightMax = 0;
    long water = 0;
    while (lo < hi) {
        if (height[lo] < height[hi]) {
            leftMax = Math.max(leftMax, height[lo]);
            water += leftMax - height[lo++];
        } else {
            rightMax = Math.max(rightMax, height[hi]);
            water += rightMax - height[hi--];
        }
    }
    return water;
}""",
    ),
    # ------------------------------------------------------------------ intervals
    dict(
        slug="merge-intervals", title="Merge Intervals", level="intermediate", topics=["array", "sorting", "intervals"],
        sheets=["blind-75", "neetcode-150", "striver-sde", "babbar-450"], url=LC + "merge-intervals/",
        time="O(n log n)", space="O(n)", inputs=["matrix"], output="matrix",
        io="Line 1: `n`. Next `n` lines: `start end`. Output: the merged intervals, one per line, sorted by start.",
        statement="Merge all overlapping intervals and return the non-overlapping intervals that cover the same ranges. Intervals that only touch (`[1,4]` and `[4,5]`) count as overlapping.",
        intuition="Repeatedly look for any two intervals that overlap and replace them by their union until nothing changes: `O(n^2)` or worse.",
        approach="Sort by start. Walk through the intervals keeping the last merged interval: if the next one starts at or before the current end, extend the end to `max(end, next.end)`; otherwise start a new merged interval. Taking the `max` handles an interval that is completely contained in the previous one.",
        deeper="- If intervals arrive online, keep them in an ordered map (interval tree / `std::map`) and merge on insert in `O(log n)` amortised.\n- A sweep line over +1/-1 events answers related questions: maximum overlap, meeting rooms needed.\n- With small integer endpoints, a difference array avoids sorting.",
        tests=[("4\n1 3\n2 6\n8 10\n15 18\n", "1 6\n8 10\n15 18\n"), ("2\n1 4\n4 5\n", "1 5\n"), ("1\n5 7\n", "5 7\n"), ("3\n1 10\n2 3\n4 5\n", "1 10\n"), ("3\n5 6\n1 2\n3 4\n", "1 2\n3 4\n5 6\n"), ("0\n", "")],
        cpp="""
vector<vector<int>> solve(vector<vector<int>> &intervals) {
    sort(intervals.begin(), intervals.end());
    vector<vector<int>> merged;
    for (auto &cur : intervals) {
        if (!merged.empty() && cur[0] <= merged.back()[1])
            merged.back()[1] = max(merged.back()[1], cur[1]);  // overlaps: extend
        else
            merged.push_back(cur);
    }
    return merged;
}""",
        py="""
def solve(intervals):
    intervals.sort()
    merged = []
    for start, end in intervals:
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)  # overlaps: extend
        else:
            merged.append([start, end])
    return merged""",
        java="""
static int[][] solve(int[][] intervals) {
    Arrays.sort(intervals, (a, b) -> a[0] != b[0] ? Integer.compare(a[0], b[0]) : Integer.compare(a[1], b[1]));
    List<int[]> merged = new ArrayList<>();
    for (int[] cur : intervals) {
        if (!merged.isEmpty() && cur[0] <= merged.get(merged.size() - 1)[1]) {
            int[] last = merged.get(merged.size() - 1);
            last[1] = Math.max(last[1], cur[1]); // overlaps: extend
        } else {
            merged.add(new int[] {cur[0], cur[1]});
        }
    }
    return merged.toArray(new int[0][]);
}""",
    ),
    # ------------------------------------------------------------------ linked lists
    dict(
        slug="reverse-linked-list", title="Reverse Linked List", level="beginner", topics=["linked-list"],
        sheets=["blind-75", "neetcode-150", "striver-sde", "babbar-450"], url=LC + "reverse-linked-list/",
        time="O(n)", space="O(1)", inputs=["list"], output="list",
        io="Line 1: the list values from head to tail (may be empty). Output: the reversed list.",
        statement="Reverse a singly linked list and return the new head.",
        intuition="Copy the values into an array, then write them back in reverse order. It works but uses `O(n)` extra memory and does not change the links.",
        approach="Walk the list once with three pointers. For each node, remember its `next`, point the node back at `prev`, then advance: `prev` becomes the current node and the current node becomes the saved `next`. When the walk ends, `prev` is the new head.",
        deeper="- The recursive version is elegant but uses `O(n)` stack and can overflow on long lists.\n- The same pointer dance is the building block for reversing a sub-list, reversing in groups of `k`, and checking a palindrome list in `O(1)` space.",
        tests=[("1 2 3 4 5\n", "5 4 3 2 1\n"), ("1 2\n", "2 1\n"), ("\n", "\n"), ("7\n", "7\n"), ("1 1 2\n", "2 1 1\n")],
        cpp="""
ListNode *solve(ListNode *head) {
    ListNode *prev = nullptr;
    while (head) {
        ListNode *next = head->next;
        head->next = prev;
        prev = head;
        head = next;
    }
    return prev;
}""",
        py="""
def solve(head):
    prev = None
    while head:
        head.next, prev, head = prev, head, head.next
    return prev""",
        java="""
static ListNode solve(ListNode head) {
    ListNode prev = null;
    while (head != null) {
        ListNode next = head.next;
        head.next = prev;
        prev = head;
        head = next;
    }
    return prev;
}""",
    ),
    dict(
        slug="merge-two-sorted-lists", title="Merge Two Sorted Lists", level="beginner", topics=["linked-list", "two-pointers"],
        sheets=["blind-75", "neetcode-150", "striver-sde"], url=LC + "merge-two-sorted-lists/",
        time="O(n + m)", space="O(1)", inputs=["list", "list"], output="list",
        io="Line 1: first sorted list. Line 2: second sorted list (either may be empty). Output: the merged sorted list.",
        statement="Merge two sorted linked lists into one sorted list by splicing together their nodes.",
        intuition="Collect all values, sort them and build a new list: `O((n+m) log(n+m))` and it ignores that the inputs are already sorted.",
        approach="Use a dummy head so the first node needs no special case. Repeatedly attach the smaller of the two front nodes to the tail and advance that list. When one list runs out, attach the rest of the other. Taking from the first list on ties keeps the merge stable.",
        deeper="- This is the merge step of merge sort; on linked lists it needs no extra memory, which is why merge sort is the standard sort for lists.\n- Merging `k` lists: use a min-heap of the `k` fronts (`O(N log k)`) or merge pairwise.",
        tests=[("1 2 4\n1 3 4\n", "1 1 2 3 4 4\n"), ("\n\n", "\n"), ("\n0\n", "0\n"), ("5\n1 2 3\n", "1 2 3 5\n"), ("1 1\n1\n", "1 1 1\n")],
        cpp="""
ListNode *solve(ListNode *a, ListNode *b) {
    ListNode dummy(0), *tail = &dummy;
    while (a && b) {
        if (a->val <= b->val) { tail->next = a; a = a->next; }
        else { tail->next = b; b = b->next; }
        tail = tail->next;
    }
    tail->next = a ? a : b;
    return dummy.next;
}""",
        py="""
def solve(a, b):
    dummy = tail = ListNode()
    while a and b:
        if a.val <= b.val:
            tail.next, a = a, a.next
        else:
            tail.next, b = b, b.next
        tail = tail.next
    tail.next = a or b
    return dummy.next""",
        java="""
static ListNode solve(ListNode a, ListNode b) {
    ListNode dummy = new ListNode(0), tail = dummy;
    while (a != null && b != null) {
        if (a.val <= b.val) { tail.next = a; a = a.next; }
        else { tail.next = b; b = b.next; }
        tail = tail.next;
    }
    tail.next = (a != null) ? a : b;
    return dummy.next;
}""",
    ),
    # ------------------------------------------------------------------ trees
    dict(
        slug="maximum-depth-of-binary-tree", title="Maximum Depth of Binary Tree", level="beginner",
        topics=["tree", "dfs", "bfs"], sheets=["blind-75", "neetcode-150", "striver-sde", "babbar-450"],
        url=LC + "maximum-depth-of-binary-tree/", time="O(n)", space="O(h)", inputs=["tree"], output="int",
        io="Line 1: the tree in level order with `null` for missing children (LeetCode format; empty line = empty tree). Output: the depth.",
        statement="Return the maximum depth of a binary tree: the number of nodes on the longest path from the root down to a leaf.",
        intuition="The depth of a tree is 1 (the root) plus the depth of its deeper subtree. An empty tree has depth 0.",
        approach="Translate the definition directly into recursion: `depth(node) = 0` if the node is null, otherwise `1 + max(depth(left), depth(right))`. Every node is visited once.",
        deeper="- Recursion depth equals the tree height `h`; on a degenerate (linked-list shaped) tree that is `n` and can overflow the call stack. An iterative BFS counting levels uses `O(width)` memory instead.\n- The same post-order shape (combine the children's answers) solves diameter, balanced-tree check and maximum path sum.",
        tests=[("3 9 20 null null 15 7\n", "3\n"), ("1 null 2\n", "2\n"), ("\n", "0\n"), ("0\n", "1\n"), ("1 2 3 4 null null null 5\n", "4\n")],
        cpp="""
int solve(TreeNode *root) {
    if (!root) return 0;
    return 1 + max(solve(root->left), solve(root->right));
}""",
        py="""
def solve(root):
    if root is None:
        return 0
    return 1 + max(solve(root.left), solve(root.right))""",
        java="""
static int solve(TreeNode root) {
    if (root == null) return 0;
    return 1 + Math.max(solve(root.left), solve(root.right));
}""",
    ),
    dict(
        slug="invert-binary-tree", title="Invert Binary Tree", level="beginner", topics=["tree", "dfs"],
        sheets=["blind-75", "neetcode-150", "babbar-450"], url=LC + "invert-binary-tree/", time="O(n)", space="O(h)",
        inputs=["tree"], output="ints",
        io="Line 1: the tree in level order with `null` for missing children. Output: the **pre-order traversal** of the inverted tree (empty line for an empty tree).",
        statement="Invert a binary tree: swap the left and right child of every node. (The tests print the pre-order traversal of the result.)",
        intuition="Inverting a tree means mirroring it. Mirror the root by swapping its two children; the subtrees then need the same treatment.",
        approach="Recursively: swap the children of the current node, then invert each child. The order (swap before or after recursing) does not matter as long as every node is swapped exactly once.",
        deeper="- An explicit stack or queue avoids recursion-depth limits on skewed trees.\n- Two trees are mirror images exactly when one equals the inversion of the other; that observation solves Symmetric Tree.",
        tests=[("4 2 7 1 3 6 9\n", "4 7 9 6 2 3 1\n"), ("2 1 3\n", "2 3 1\n"), ("\n", "\n"), ("1\n", "1\n"), ("1 2\n", "1 2\n"), ("1 2 null 3\n", "1 2 3\n")],
        cpp="""
static void invert(TreeNode *node) {
    if (!node) return;
    swap(node->left, node->right);
    invert(node->left);
    invert(node->right);
}

static void preorder(TreeNode *node, vector<int> &out) {
    if (!node) return;
    out.push_back(node->val);
    preorder(node->left, out);
    preorder(node->right, out);
}

vector<int> solve(TreeNode *root) {
    invert(root);
    vector<int> out;
    preorder(root, out);  // traversal only so the result can be printed and tested
    return out;
}""",
        py="""
def invert(node):
    if node is None:
        return
    node.left, node.right = node.right, node.left
    invert(node.left)
    invert(node.right)


def preorder(node, out):
    if node is None:
        return
    out.append(node.val)
    preorder(node.left, out)
    preorder(node.right, out)


def solve(root):
    invert(root)
    out = []
    preorder(root, out)  # traversal only so the result can be printed and tested
    return out""",
        java="""
static void invert(TreeNode node) {
    if (node == null) return;
    TreeNode t = node.left;
    node.left = node.right;
    node.right = t;
    invert(node.left);
    invert(node.right);
}

static void preorder(TreeNode node, List<Integer> out) {
    if (node == null) return;
    out.add(node.val);
    preorder(node.left, out);
    preorder(node.right, out);
}

static int[] solve(TreeNode root) {
    invert(root);
    List<Integer> out = new ArrayList<>();
    preorder(root, out); // traversal only so the result can be printed and tested
    int[] ans = new int[out.size()];
    for (int i = 0; i < ans.length; i++) ans[i] = out.get(i);
    return ans;
}""",
    ),
    # ------------------------------------------------------------------ dynamic programming
    dict(
        slug="climbing-stairs", title="Climbing Stairs", level="beginner", topics=["dynamic-programming", "math"],
        sheets=["blind-75", "neetcode-150"], url=LC + "climbing-stairs/", time="O(n)", space="O(1)",
        inputs=["int"], output="long",
        io="Line 1: `n` (0 <= n <= 90). Output: the number of ways.",
        statement="You climb a staircase of `n` steps taking 1 or 2 steps at a time. In how many distinct ways can you reach the top?",
        intuition="The last move was either a 1-step from stair `n-1` or a 2-step from stair `n-2`, so `ways(n) = ways(n-1) + ways(n-2)`. Plain recursion recomputes the same values over and over: `O(2^n)`.",
        approach="Compute the values bottom-up. Only the previous two values are ever needed, so two variables replace the whole table. `ways(0) = 1` (one way to stay put) and `ways(1) = 1`.",
        deeper="- These are the Fibonacci numbers; matrix exponentiation or fast doubling gives `O(log n)`.\n- The result overflows 32 bits at `n = 46` and 64 bits at `n = 92`, which is why real problems ask for the answer modulo a prime.\n- Generalisation: steps from a set `S` gives `ways(n) = sum(ways(n - s))`, the unbounded 'count compositions' DP.",
        tests=[("2\n", "2\n"), ("3\n", "3\n"), ("1\n", "1\n"), ("0\n", "1\n"), ("10\n", "89\n"), ("45\n", "1836311903\n"), ("50\n", "20365011074\n")],
        cpp="""
long long solve(int n) {
    long long prev = 1, cur = 1;  // ways(0), ways(1)
    for (int i = 2; i <= n; i++) {
        long long next = prev + cur;
        prev = cur;
        cur = next;
    }
    return cur;
}""",
        py="""
def solve(n):
    prev, cur = 1, 1  # ways(0), ways(1)
    for _ in range(2, n + 1):
        prev, cur = cur, prev + cur
    return cur""",
        java="""
static long solve(int n) {
    long prev = 1, cur = 1; // ways(0), ways(1)
    for (int i = 2; i <= n; i++) {
        long next = prev + cur;
        prev = cur;
        cur = next;
    }
    return cur;
}""",
    ),
    dict(
        slug="house-robber", title="House Robber", level="intermediate", topics=["dynamic-programming", "array"],
        sheets=["blind-75", "neetcode-150"], url=LC + "house-robber/", time="O(n)", space="O(1)",
        inputs=["ints"], output="long",
        io="Line 1: `nums`, the money in each house (may be empty). Output: the maximum amount.",
        statement="Houses in a row each hold some money. You cannot rob two adjacent houses. Return the maximum amount you can rob.",
        intuition="For each house decide rob / skip and try all combinations (`O(2^n)`). Greedy 'take every other house' fails: for `[2, 1, 1, 2]` the best is houses 0 and 3 (total 4).",
        approach="Let `best(i)` be the answer for the first `i` houses. For house `i` either skip it (`best(i-1)`) or rob it and add the best of the houses before its neighbour (`best(i-2) + nums[i]`). Keep only the last two values.",
        deeper="- Circular street (House Robber II): solve the line twice, once without the first house and once without the last.\n- On a tree (House Robber III): return a pair (rob this node, skip this node) from each subtree.\n- General form: maximum-weight independent set, easy on paths and trees, NP-hard on general graphs.",
        tests=[("1 2 3 1\n", "4\n"), ("2 7 9 3 1\n", "12\n"), ("\n", "0\n"), ("5\n", "5\n"), ("2 1 1 2\n", "4\n"), ("0 0 0\n", "0\n")],
        cpp="""
long long solve(vector<int> &nums) {
    long long skipPrev = 0, takePrev = 0;  // best up to i-2, best up to i-1
    for (int x : nums) {
        long long cur = max(takePrev, skipPrev + x);
        skipPrev = takePrev;
        takePrev = cur;
    }
    return takePrev;
}""",
        py="""
def solve(nums):
    two_back, one_back = 0, 0  # best up to i-2, best up to i-1
    for x in nums:
        two_back, one_back = one_back, max(one_back, two_back + x)
    return one_back""",
        java="""
static long solve(int[] nums) {
    long twoBack = 0, oneBack = 0; // best up to i-2, best up to i-1
    for (int x : nums) {
        long cur = Math.max(oneBack, twoBack + x);
        twoBack = oneBack;
        oneBack = cur;
    }
    return oneBack;
}""",
    ),
    dict(
        slug="coin-change", title="Coin Change", level="intermediate", topics=["dynamic-programming"],
        sheets=["blind-75", "neetcode-150", "babbar-450"], url=LC + "coin-change/", time="O(amount * coins)", space="O(amount)",
        inputs=["ints", "int"], output="int",
        io="Line 1: the coin denominations. Line 2: `amount`. Output: the fewest coins needed, or `-1`.",
        statement="Given coin denominations (unlimited supply of each) and an amount, return the fewest coins that make up the amount, or `-1` if it cannot be made.",
        intuition="Greedy 'largest coin first' is wrong in general: with coins `[1, 3, 4]` and amount `6` greedy gives `4+1+1` (3 coins) but `3+3` uses 2. Trying every combination recursively is exponential.",
        approach="Let `dp[a]` be the fewest coins for amount `a`, with `dp[0] = 0`. For every amount from 1 upward, try each coin `c <= a`: `dp[a] = min(dp[a], dp[a - c] + 1)`. Use a sentinel larger than any real answer (`amount + 1`) for 'impossible'.",
        deeper="- This is the unbounded knapsack / shortest path in a graph where amounts are nodes; BFS from 0 finds the same answer.\n- Counting the number of ways (Coin Change II) needs the coin loop on the outside to avoid counting permutations.\n- Greedy is optimal only for 'canonical' coin systems such as most real currencies.",
        tests=[("1 2 5\n11\n", "3\n"), ("2\n3\n", "-1\n"), ("1\n0\n", "0\n"), ("1 3 4\n6\n", "2\n"), ("5 10\n3\n", "-1\n"), ("186 419 83 408\n6249\n", "20\n")],
        cpp="""
int solve(vector<int> &coins, int amount) {
    const int INF = amount + 1;  // larger than any real answer
    vector<int> dp(amount + 1, INF);
    dp[0] = 0;
    for (int a = 1; a <= amount; a++)
        for (int c : coins)
            if (c <= a) dp[a] = min(dp[a], dp[a - c] + 1);
    return dp[amount] == INF ? -1 : dp[amount];
}""",
        py="""
def solve(coins, amount):
    inf = amount + 1  # larger than any real answer
    dp = [0] + [inf] * amount
    for a in range(1, amount + 1):
        for c in coins:
            if c <= a and dp[a - c] + 1 < dp[a]:
                dp[a] = dp[a - c] + 1
    return -1 if dp[amount] == inf else dp[amount]""",
        java="""
static int solve(int[] coins, int amount) {
    final int inf = amount + 1; // larger than any real answer
    int[] dp = new int[amount + 1];
    Arrays.fill(dp, inf);
    dp[0] = 0;
    for (int a = 1; a <= amount; a++)
        for (int c : coins)
            if (c <= a) dp[a] = Math.min(dp[a], dp[a - c] + 1);
    return dp[amount] == inf ? -1 : dp[amount];
}""",
    ),
    dict(
        slug="longest-increasing-subsequence", title="Longest Increasing Subsequence", level="intermediate",
        topics=["dynamic-programming", "binary-search"], sheets=["blind-75", "neetcode-150", "striver-sde", "babbar-450"],
        url=LC + "longest-increasing-subsequence/", time="O(n log n)", space="O(n)", inputs=["ints"], output="int",
        io="Line 1: `nums` (may be empty). Output: the length of the longest strictly increasing subsequence.",
        statement="Return the length of the longest strictly increasing subsequence of `nums` (elements need not be adjacent).",
        intuition="`dp[i]` = length of the longest increasing subsequence ending at `i` = 1 + the best `dp[j]` over earlier `j` with `nums[j] < nums[i]`. That is `O(n^2)`.",
        approach="Maintain `tails`, where `tails[k]` is the smallest possible last value of an increasing subsequence of length `k+1`. `tails` is always sorted. For each number, binary-search the first entry `>= x`: replace it with `x` (a better, smaller tail), or append `x` if every entry is smaller. The answer is the length of `tails`. Note that `tails` is generally **not** an actual subsequence, only its length is meaningful.",
        deeper="- Use 'first entry `> x`' (upper bound) instead to get the longest non-decreasing subsequence.\n- To reconstruct a subsequence, store for each element the index of its predecessor.\n- Related: Russian Doll Envelopes (sort then LIS), patience sorting, and Dilworth's theorem (minimum number of decreasing sequences covering the array).",
        tests=[("10 9 2 5 3 7 101 18\n", "4\n"), ("0 1 0 3 2 3\n", "4\n"), ("7 7 7 7\n", "1\n"), ("\n", "0\n"), ("5\n", "1\n"), ("1 2 3 4 5\n", "5\n"), ("5 4 3 2 1\n", "1\n")],
        cpp="""
int solve(vector<int> &nums) {
    vector<int> tails;  // tails[k] = smallest tail of an increasing subsequence of length k+1
    for (int x : nums) {
        auto it = lower_bound(tails.begin(), tails.end(), x);
        if (it == tails.end()) tails.push_back(x);
        else *it = x;
    }
    return tails.size();
}""",
        py_imports=["from bisect import bisect_left"],
        py="""
def solve(nums):
    tails = []  # tails[k] = smallest tail of an increasing subsequence of length k+1
    for x in nums:
        i = bisect_left(tails, x)
        if i == len(tails):
            tails.append(x)
        else:
            tails[i] = x
    return len(tails)""",
        java="""
static int solve(int[] nums) {
    int[] tails = new int[nums.length]; // tails[k] = smallest tail of an increasing subsequence of length k+1
    int size = 0;
    for (int x : nums) {
        int lo = 0, hi = size; // first index with tails[index] >= x
        while (lo < hi) {
            int mid = lo + (hi - lo) / 2;
            if (tails[mid] < x) lo = mid + 1;
            else hi = mid;
        }
        tails[lo] = x;
        if (lo == size) size++;
    }
    return size;
}""",
    ),
    dict(
        slug="word-break", title="Word Break", level="intermediate", topics=["dynamic-programming", "string", "hash-set"],
        sheets=["blind-75", "neetcode-150", "striver-sde", "babbar-450"], url=LC + "word-break/", time="O(n^2) substring checks",
        space="O(n + dictionary)", inputs=["str", "strs"], output="bool",
        io="Line 1: `s`. Line 2: the dictionary words (space-separated). Output: `true` or `false`.",
        statement="Return `true` if `s` can be split into a sequence of one or more dictionary words. Words may be reused.",
        intuition="Try every prefix that is a word and recurse on the rest. Without memoisation this is exponential (think of `aaaa...ab` with words `a`, `aa`, `aaa`).",
        approach="`dp[i]` is true when the first `i` characters can be segmented; `dp[0]` is true (empty prefix). For each `i`, look for a split point `j < i` with `dp[j]` true and `s[j..i)` in the dictionary. Only split points within the longest word length need checking.",
        deeper="- A trie over the dictionary lets you extend all candidate words from a position in one walk.\n- Returning every segmentation (Word Break II) can produce exponentially many answers; memoise per start index.\n- Tokenisers for languages without spaces use the same DP with word probabilities (Viterbi).",
        tests=[("leetcode\nleet code\n", "true\n"), ("applepenapple\napple pen\n", "true\n"), ("catsandog\ncats dog sand and cat\n", "false\n"), ("a\na\n", "true\n"), ("aaaaaaa\naaaa aaa\n", "true\n"), ("aaaaaaab\na aa aaa\n", "false\n"), ("cars\ncar ca rs\n", "true\n")],
        cpp="""
bool solve(const string &s, vector<string> &words) {
    unordered_set<string> dict(words.begin(), words.end());
    size_t longest = 0;
    for (const string &w : words) longest = max(longest, w.size());
    int n = s.size();
    vector<bool> dp(n + 1, false);  // dp[i]: first i characters can be segmented
    dp[0] = true;
    for (int i = 1; i <= n; i++)
        for (int j = i - 1; j >= 0 && (size_t)(i - j) <= longest; j--)
            if (dp[j] && dict.count(s.substr(j, i - j))) {
                dp[i] = true;
                break;
            }
    return dp[n];
}""",
        py="""
def solve(s, words):
    dictionary = set(words)
    longest = max(map(len, words), default=0)
    n = len(s)
    dp = [True] + [False] * n  # dp[i]: first i characters can be segmented
    for i in range(1, n + 1):
        for j in range(i - 1, max(i - longest, 0) - 1, -1):
            if dp[j] and s[j:i] in dictionary:
                dp[i] = True
                break
    return dp[n]""",
        java="""
static boolean solve(String s, String[] words) {
    Set<String> dict = new HashSet<>(Arrays.asList(words));
    int longest = 0;
    for (String w : words) longest = Math.max(longest, w.length());
    int n = s.length();
    boolean[] dp = new boolean[n + 1]; // dp[i]: first i characters can be segmented
    dp[0] = true;
    for (int i = 1; i <= n; i++)
        for (int j = i - 1; j >= 0 && i - j <= longest; j--)
            if (dp[j] && dict.contains(s.substring(j, i))) {
                dp[i] = true;
                break;
            }
    return dp[n];
}""",
    ),
    dict(
        slug="longest-palindromic-substring", title="Longest Palindromic Substring", level="intermediate",
        topics=["string", "two-pointers", "dynamic-programming"], sheets=["blind-75", "neetcode-150", "babbar-450"],
        url=LC + "longest-palindromic-substring/", time="O(n^2)", space="O(1)", inputs=["str"], output="str",
        io="Line 1: `s` (non-empty). Output: the longest palindromic substring; if several have the same length, the one that starts first.",
        statement="Return the longest substring of `s` that reads the same forwards and backwards.",
        intuition="Check every substring with a palindrome test: `O(n^3)`.",
        approach="Every palindrome has a centre: a single character (odd length) or the gap between two characters (even length). For each of the `2n - 1` centres, expand outward while the two ends match and keep the longest span. Updating only on a strictly longer span keeps the earliest answer on ties.",
        deeper="- Manacher's algorithm reuses previously computed spans to reach `O(n)`.\n- The `dp[i][j]` formulation costs `O(n^2)` memory but extends to counting palindromic substrings and to palindrome partitioning.\n- Longest palindromic *subsequence* is a different problem (LCS of the string with its reverse).",
        tests=[("babad\n", "bab\n"), ("cbbd\n", "bb\n"), ("a\n", "a\n"), ("ac\n", "a\n"), ("racecar\n", "racecar\n"), ("abacdfgdcaba\n", "aba\n"), ("aaaa\n", "aaaa\n")],
        cpp="""
string solve(const string &s) {
    int n = s.size(), bestStart = 0, bestLen = 0;
    for (int center = 0; center < 2 * n - 1; center++) {
        int lo = center / 2, hi = lo + center % 2;  // odd length when center is even
        while (lo >= 0 && hi < n && s[lo] == s[hi]) {
            lo--;
            hi++;
        }
        int len = hi - lo - 1;
        if (len > bestLen) {
            bestLen = len;
            bestStart = lo + 1;
        }
    }
    return s.substr(bestStart, bestLen);
}""",
        py="""
def solve(s):
    n = len(s)
    best_start = best_len = 0
    for center in range(2 * n - 1):
        lo = center // 2
        hi = lo + center % 2  # odd length when center is even
        while lo >= 0 and hi < n and s[lo] == s[hi]:
            lo -= 1
            hi += 1
        length = hi - lo - 1
        if length > best_len:
            best_len = length
            best_start = lo + 1
    return s[best_start:best_start + best_len]""",
        java="""
static String solve(String s) {
    int n = s.length(), bestStart = 0, bestLen = 0;
    for (int center = 0; center < 2 * n - 1; center++) {
        int lo = center / 2, hi = lo + center % 2; // odd length when center is even
        while (lo >= 0 && hi < n && s.charAt(lo) == s.charAt(hi)) {
            lo--;
            hi++;
        }
        int len = hi - lo - 1;
        if (len > bestLen) {
            bestLen = len;
            bestStart = lo + 1;
        }
    }
    return s.substring(bestStart, bestStart + bestLen);
}""",
    ),
    # ------------------------------------------------------------------ graphs
    dict(
        slug="number-of-islands", title="Number of Islands", level="intermediate", topics=["graph", "dfs", "bfs", "matrix"],
        sheets=["blind-75", "neetcode-150", "striver-sde"], url=LC + "number-of-islands/", time="O(rows * cols)",
        space="O(rows * cols)", inputs=["lines"], output="int",
        io="Line 1: the number of rows `r`. Next `r` lines: strings of `1` (land) and `0` (water). Output: the number of islands.",
        statement="Count the islands in a grid. An island is a group of land cells connected horizontally or vertically.",
        intuition="Every land cell belongs to exactly one island. If, on finding a land cell, you could mark its whole island as counted, then the number of times you start a new marking is the answer.",
        approach="Scan all cells. On an unvisited land cell, increment the count and flood-fill from it (BFS or DFS over the four neighbours), turning visited land into water so it is never counted again. The reference solutions use an explicit queue (BFS) so that a very large island cannot overflow the call stack.",
        deeper="- Union-Find solves the same problem and also supports the online version (cells turning into land one at a time).\n- If the grid must not be modified, use a separate visited matrix.\n- For grids that do not fit in memory, process row by row with Union-Find over the boundary row.",
        tests=[("4\n11110\n11010\n11000\n00000\n", "1\n"), ("4\n11000\n11000\n00100\n00011\n", "3\n"), ("0\n", "0\n"), ("1\n0\n", "0\n"), ("1\n1\n", "1\n"), ("3\n101\n010\n101\n", "5\n")],
        cpp="""
int solve(vector<string> &grid) {
    int rows = grid.size(), cols = rows ? grid[0].size() : 0, islands = 0;
    const int dr[] = {1, -1, 0, 0}, dc[] = {0, 0, 1, -1};
    for (int r = 0; r < rows; r++)
        for (int c = 0; c < cols; c++) {
            if (grid[r][c] != '1') continue;
            islands++;
            queue<pair<int, int>> q;
            q.push({r, c});
            grid[r][c] = '0';  // mark visited
            while (!q.empty()) {
                auto [cr, cc] = q.front();
                q.pop();
                for (int d = 0; d < 4; d++) {
                    int nr = cr + dr[d], nc = cc + dc[d];
                    if (nr >= 0 && nr < rows && nc >= 0 && nc < cols && grid[nr][nc] == '1') {
                        grid[nr][nc] = '0';
                        q.push({nr, nc});
                    }
                }
            }
        }
    return islands;
}""",
        py_imports=["from collections import deque"],
        py="""
def solve(rows_in):
    grid = [list(row) for row in rows_in]
    rows = len(grid)
    cols = len(grid[0]) if rows else 0
    islands = 0
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] != "1":
                continue
            islands += 1
            queue = deque([(r, c)])
            grid[r][c] = "0"  # mark visited
            while queue:
                cr, cc = queue.popleft()
                for nr, nc in ((cr + 1, cc), (cr - 1, cc), (cr, cc + 1), (cr, cc - 1)):
                    if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == "1":
                        grid[nr][nc] = "0"
                        queue.append((nr, nc))
    return islands""",
        java="""
static int solve(String[] lines) {
    int rows = lines.length, cols = rows > 0 ? lines[0].length() : 0, islands = 0;
    char[][] grid = new char[rows][];
    for (int r = 0; r < rows; r++) grid[r] = lines[r].toCharArray();
    int[] dr = {1, -1, 0, 0}, dc = {0, 0, 1, -1};
    for (int r = 0; r < rows; r++)
        for (int c = 0; c < cols; c++) {
            if (grid[r][c] != '1') continue;
            islands++;
            Deque<int[]> q = new ArrayDeque<>();
            q.add(new int[] {r, c});
            grid[r][c] = '0'; // mark visited
            while (!q.isEmpty()) {
                int[] cur = q.poll();
                for (int d = 0; d < 4; d++) {
                    int nr = cur[0] + dr[d], nc = cur[1] + dc[d];
                    if (nr >= 0 && nr < rows && nc >= 0 && nc < cols && grid[nr][nc] == '1') {
                        grid[nr][nc] = '0';
                        q.add(new int[] {nr, nc});
                    }
                }
            }
        }
    return islands;
}""",
    ),
    dict(
        slug="course-schedule", title="Course Schedule", level="intermediate", topics=["graph", "topological-sort", "bfs"],
        sheets=["blind-75", "neetcode-150"], url=LC + "course-schedule/", time="O(V + E)", space="O(V + E)",
        inputs=["int", "matrix"], output="bool",
        io="Line 1: `numCourses`. Line 2: the number of prerequisite pairs `p`. Next `p` lines: `a b`, meaning course `b` must be taken before course `a`. Output: `true` if all courses can be finished.",
        statement="There are `numCourses` courses labelled `0..numCourses-1` and a list of prerequisite pairs. Decide whether it is possible to finish all courses, i.e. whether the prerequisite graph has no cycle.",
        intuition="You can take a course once all its prerequisites are done. Courses with no prerequisites can be taken immediately; taking them may unlock others. If you get stuck with courses remaining, they depend on each other in a cycle.",
        approach="Kahn's algorithm. Build the graph `b -> a` and count incoming edges (in-degree) for every course. Put all courses with in-degree 0 in a queue. Repeatedly remove a course, count it, and decrement the in-degree of the courses it unlocks, queueing any that reach 0. All courses can be finished exactly when the number removed equals `numCourses`.",
        deeper="- DFS with three colours (unvisited / in progress / done) detects a back edge and is the usual alternative; it also yields a topological order in reverse finishing order.\n- The order of removal is a valid schedule (Course Schedule II). Using a priority queue gives the lexicographically smallest one.\n- Build systems, package managers and spreadsheet recalculation are all topological sorts with cycle detection.",
        tests=[("2\n1\n1 0\n", "true\n"), ("2\n2\n1 0\n0 1\n", "false\n"), ("1\n0\n", "true\n"), ("4\n4\n1 0\n2 0\n3 1\n3 2\n", "true\n"), ("3\n3\n0 1\n1 2\n2 0\n", "false\n"), ("5\n0\n", "true\n"), ("3\n1\n1 1\n", "false\n")],
        cpp="""
bool solve(int numCourses, vector<vector<int>> &prerequisites) {
    vector<vector<int>> unlocks(numCourses);
    vector<int> indegree(numCourses, 0);
    for (auto &p : prerequisites) {
        unlocks[p[1]].push_back(p[0]);  // p[1] must come before p[0]
        indegree[p[0]]++;
    }
    queue<int> ready;
    for (int c = 0; c < numCourses; c++)
        if (indegree[c] == 0) ready.push(c);
    int taken = 0;
    while (!ready.empty()) {
        int c = ready.front();
        ready.pop();
        taken++;
        for (int next : unlocks[c])
            if (--indegree[next] == 0) ready.push(next);
    }
    return taken == numCourses;
}""",
        py_imports=["from collections import deque"],
        py="""
def solve(num_courses, prerequisites):
    unlocks = [[] for _ in range(num_courses)]
    indegree = [0] * num_courses
    for course, before in prerequisites:
        unlocks[before].append(course)  # `before` must come before `course`
        indegree[course] += 1
    ready = deque(c for c in range(num_courses) if indegree[c] == 0)
    taken = 0
    while ready:
        c = ready.popleft()
        taken += 1
        for nxt in unlocks[c]:
            indegree[nxt] -= 1
            if indegree[nxt] == 0:
                ready.append(nxt)
    return taken == num_courses""",
        java="""
static boolean solve(int numCourses, int[][] prerequisites) {
    List<List<Integer>> unlocks = new ArrayList<>();
    for (int i = 0; i < numCourses; i++) unlocks.add(new ArrayList<>());
    int[] indegree = new int[numCourses];
    for (int[] p : prerequisites) {
        unlocks.get(p[1]).add(p[0]); // p[1] must come before p[0]
        indegree[p[0]]++;
    }
    Deque<Integer> ready = new ArrayDeque<>();
    for (int c = 0; c < numCourses; c++)
        if (indegree[c] == 0) ready.add(c);
    int taken = 0;
    while (!ready.isEmpty()) {
        int c = ready.poll();
        taken++;
        for (int next : unlocks.get(c))
            if (--indegree[next] == 0) ready.add(next);
    }
    return taken == numCourses;
}""",
    ),
    # ------------------------------------------------------------------ hard
    dict(
        slug="median-of-two-sorted-arrays", title="Median of Two Sorted Arrays", level="experienced",
        topics=["array", "binary-search", "divide-and-conquer"], sheets=["neetcode-150", "striver-sde", "babbar-450"],
        url=LC + "median-of-two-sorted-arrays/", time="O(log(min(m, n)))", space="O(1)", inputs=["ints", "ints"], output="double",
        io="Line 1: first sorted array. Line 2: second sorted array (one of them may be empty, not both). Output: the median with one decimal place.",
        statement="Given two sorted arrays, return the median of all their elements combined. The required running time is `O(log(m + n))`.",
        intuition="Merge the two arrays (or just walk the merge until the middle): `O(m + n)`.",
        approach="Split the combined data into a left half and a right half of equal size (the left gets the extra element when the total is odd). If the left half takes `i` elements from the shorter array `A`, it must take `j = half - i` from `B`. The split is correct when `A[i-1] <= B[j]` and `B[j-1] <= A[i]`. Binary-search `i` on the shorter array: if `A[i-1] > B[j]` take fewer from `A`, otherwise take more. Use minus/plus infinity for missing neighbours at the edges. The median is then the max of the left side (odd total) or the average of that and the min of the right side (even total).",
        deeper="- Searching the shorter array guarantees `j` stays in range and gives `O(log(min(m, n)))`.\n- The same partition idea finds the k-th smallest element of two sorted arrays.\n- Average with `(a + b) / 2.0` in floating point (or 64-bit) to avoid 32-bit overflow.\n- For `k` sorted arrays or streams, use heaps or a binary search on the value range instead.",
        tests=[("1 3\n2\n", "2.0\n"), ("1 2\n3 4\n", "2.5\n"), ("\n1\n", "1.0\n"), ("2\n\n", "2.0\n"), ("0 0\n0 0\n", "0.0\n"), ("1 2 3 4 5\n6 7 8 9 10 11\n", "6.0\n"), ("1 1 3 3\n1 1 3 3\n", "2.0\n"), ("100000 100001\n100002\n", "100001.0\n")],
        cpp="""
double solve(vector<int> &a, vector<int> &b) {
    if (a.size() > b.size()) return solve(b, a);  // binary search on the shorter array
    int m = a.size(), n = b.size(), half = (m + n + 1) / 2;
    int lo = 0, hi = m;
    while (lo <= hi) {
        int i = lo + (hi - lo) / 2, j = half - i;  // take i from a and j from b
        long long aLeft = i > 0 ? a[i - 1] : LLONG_MIN, aRight = i < m ? a[i] : LLONG_MAX;
        long long bLeft = j > 0 ? b[j - 1] : LLONG_MIN, bRight = j < n ? b[j] : LLONG_MAX;
        if (aLeft > bRight) hi = i - 1;
        else if (bLeft > aRight) lo = i + 1;
        else {
            long long leftMax = max(aLeft, bLeft);
            if ((m + n) % 2 == 1) return (double)leftMax;
            return (leftMax + min(aRight, bRight)) / 2.0;
        }
    }
    return 0.0;  // unreachable for valid (sorted, not both empty) input
}""",
        py="""
def solve(a, b):
    if len(a) > len(b):
        a, b = b, a  # binary search on the shorter array
    m, n = len(a), len(b)
    half = (m + n + 1) // 2
    lo, hi = 0, m
    inf = float("inf")
    while lo <= hi:
        i = lo + (hi - lo) // 2  # take i from a and j from b
        j = half - i
        a_left = a[i - 1] if i > 0 else -inf
        a_right = a[i] if i < m else inf
        b_left = b[j - 1] if j > 0 else -inf
        b_right = b[j] if j < n else inf
        if a_left > b_right:
            hi = i - 1
        elif b_left > a_right:
            lo = i + 1
        else:
            left_max = max(a_left, b_left)
            if (m + n) % 2 == 1:
                return float(left_max)
            return (left_max + min(a_right, b_right)) / 2.0
    return 0.0  # unreachable for valid (sorted, not both empty) input""",
        java="""
static double solve(int[] a, int[] b) {
    if (a.length > b.length) return solve(b, a); // binary search on the shorter array
    int m = a.length, n = b.length, half = (m + n + 1) / 2;
    int lo = 0, hi = m;
    while (lo <= hi) {
        int i = lo + (hi - lo) / 2, j = half - i; // take i from a and j from b
        long aLeft = i > 0 ? a[i - 1] : Long.MIN_VALUE, aRight = i < m ? a[i] : Long.MAX_VALUE;
        long bLeft = j > 0 ? b[j - 1] : Long.MIN_VALUE, bRight = j < n ? b[j] : Long.MAX_VALUE;
        if (aLeft > bRight) hi = i - 1;
        else if (bLeft > aRight) lo = i + 1;
        else {
            long leftMax = Math.max(aLeft, bLeft);
            if ((m + n) % 2 == 1) return (double) leftMax;
            return (leftMax + Math.min(aRight, bRight)) / 2.0;
        }
    }
    return 0.0; // unreachable for valid (sorted, not both empty) input
}""",
    ),
]
