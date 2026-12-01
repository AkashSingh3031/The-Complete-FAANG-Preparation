#include <cassert>
#include <vector>

using namespace std;

// The judge supplies knows(A, B). This stand-in is backed by a matrix so the file builds and
// the solution can be exercised: ACQUAINTED[a][b] is true when person a knows person b.
static vector<vector<bool>> ACQUAINTED;
bool knows(int A, int B) { return ACQUAINTED[A][B]; }

/*
	This is signature of helper function 'knows'.
	You should not implement it, or speculate about its implementation.

	bool knows(int A, int B); 
	Function 'knows(A, B)' will returns "true" if the person having
	id 'A' know the person having id 'B' in the party, "false" otherwise.
*/

int findCelebrity(int n) {
 	// Write your code here.
    int c=0;
    for(int i=1;i<n;i++){
        if(knows(c,i)==1){
            c=i;
        }
     }
    for(int i=0;i<n;i++){
        if(i!=c and (knows(c,i)==1 or knows(i,c)==0))
            return -1;
       }
   return c;
}

int main() {
    ACQUAINTED = {{false, true, false}, {false, false, false}, {true, true, false}};
    assert(findCelebrity(3) == 1);  // everyone knows 1, 1 knows nobody
    ACQUAINTED = {{false, true}, {true, false}};
    assert(findCelebrity(2) == -1);  // they know each other: no celebrity
    ACQUAINTED = {{false}};
    assert(findCelebrity(1) == 0);
    return 0;
}
