#include <algorithm>

using namespace std;
void sort012(int *arr, int n)
{
   //   Write your code here
    int low = 0, mid = 0, high = n-1;
    
    while(mid <= high) {
        switch(arr[mid]) {
            case 0:
                swap(arr[low++], arr[mid++]);
                break;
            case 1:
                mid++;
                break;
            case 2:
                swap(arr[mid], arr[high--]);
        }
    }
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
