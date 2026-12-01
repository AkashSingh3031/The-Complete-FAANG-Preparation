#include <iostream>
#include <math.h>
#include <algorithm>
#include <vector>
#include <string>
#include <string.h>
#include <ctype.h>
#include <array>
#include <bitset>
#include <cassert>
#include <chrono>
#include <climits>
#include <complex>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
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
#include <string_view>
#include <tuple>
#include <unordered_map>
#include <unordered_set>
#include <utility>

using namespace std;

class Stack{
    int* arr;
    int top;

    public:
    Stack(int n)
        {
            arr = new int[n];
            top= -1;
        }
    
    void push(int x,int n)
        {
            if(top == n-1)
                {
                    cout<<"\nStack Overflow";
                    return;
                }
            
            top++;
            arr[top] = x;
        }

    void pop()
        {
            if(top == -1)
                {
                    return;
                }
            top--;
        }

    int peek()
        {
            if(top == -1)
                {
                    cout<<"\nNo element ";
                    return -1;
                }
            return arr[top];
        }

    bool empty()
        {
            return top==-1;
        }
};



int main()
    {
        int n,x;
        cin>>n;
        Stack st(n);
        

        for(int i=0;i<n;i++)
            {
                cin>>x;
                st.push(x,n);
            }
        
        for(int i=n;i>0;i--)
            {
                cout<<st.peek()<<" ";
                st.pop();
            }

        return 0; 
    }
