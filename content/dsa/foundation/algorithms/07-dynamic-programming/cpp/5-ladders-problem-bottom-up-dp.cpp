#include<iostream>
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
int ladder_problem_Bottom_up_optimised(int n,int k){
    vector<int> dp(max(n, 1) + 1);  // at least 2 slots so dp[1] exists when n == 0
    dp[0]=dp[1]=1;
    for(int i=2;i<=n;i++){
        dp[i]=2*dp[i-1];
    }
    for(int i=2;i<=n;i++){
        if(i-(k+1)>=0)
            dp[i]=2*dp[i-1] - dp[i-(k+1)];
    }
    return dp[n];
}
int main(){
    int n,k;
    cin>>n>>k;
    int ans=ladder_problem_Bottom_up_optimised(n,k);
    cout<<ans;
}
