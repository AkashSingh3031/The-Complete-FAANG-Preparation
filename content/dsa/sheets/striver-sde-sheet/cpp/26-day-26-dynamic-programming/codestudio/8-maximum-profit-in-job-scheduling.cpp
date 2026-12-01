#include <algorithm>
#include <vector>

using namespace std;
struct format{
    int deadline;
    int profit;
};
bool static comparator(struct format f1,format f2) {
    return f1.profit>f2.profit;
}

int jobScheduling(vector<vector<int>> &jobs) {
    int n = jobs.size();
    vector<struct format> job(n);
    for(int i=0;i<n;i++) {
        job[i].deadline = jobs[i][0];
        job[i].profit = jobs[i][1];
    }
    sort(job.begin(),job.begin() + n,comparator);
    int max_deadline = 0;
    for(int i=0;i<n;i++) {
        max_deadline = max(max_deadline, job[i].deadline);
    }
    vector<int> filled(max_deadline+1,-1);
    int jobProfit = 0;
    for (int i = 0; i < n; i++) {
        for (int j = job[i].deadline; j > 0; j--) {
            if (filled[j] == -1) {
                filled[j] = 0;
                jobProfit += job[i].profit;
                break;
            }
        }
    }
    return jobProfit;
}

// Compile-check entry point: this file is an online-judge solution with no driver.
// It runs no test cases; it only makes the file a complete program that builds on its own.
int main() { return 0; }
