#include <iostream>
#include <algorithm>
#include <array>
#include <bitset>
#include <cassert>
#include <cctype>
#include <chrono>
#include <climits>
#include <cmath>
#include <complex>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <ctime>
#include <deque>
#include <fstream>
#include <functional>
#include <iomanip>
#include <iterator>
#include <limits>
#include <list>
#include <map>
#include <memory>
#include <numeric>
#include <optional>
#include <queue>
#include <random>
#include <set>
#include <sstream>
#include <stack>
#include <stdexcept>
#include <string>
#include <string_view>
#include <tuple>
#include <unordered_map>
#include <unordered_set>
#include <utility>
#include <vector>
using namespace std;

void bonacciseries(long n, int m)
{
	cout << "N-bonacci Numbers = ";
	vector<int> a(max<long>(m, n + 1));  // a[n] must exist even when m <= n
	a[n - 1] = 1;
	a[n] = 1;
	for (int i = n + 1; i < m; i++)
		a[i] = 2 * a[i - 1] - a[i - n - 1];
	for (int i = 0; i < m; i++)
		cout << a[i] << " ";
	cout << endl;
}

int main()
{
	int N = 5, M = 15;
	bonacciseries(N, M);
	return 0;
}
