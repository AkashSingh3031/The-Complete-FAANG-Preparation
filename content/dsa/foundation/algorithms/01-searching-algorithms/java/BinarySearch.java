import java.util.Scanner;

public class BinarySearch {

    /**
     * Iterative binary search on arr[first..last] (inclusive), which must be sorted ascending.
     *
     * @return index of key, or -1 if it is not present
     */
    public static int binarySearch(int[] arr, int first, int last, int key) {
        while (first <= last) {
            // first + (last - first) / 2 cannot overflow, unlike (first + last) / 2
            int mid = first + (last - first) / 2;
            if (arr[mid] == key) {
                return mid;
            } else if (arr[mid] < key) {
                first = mid + 1;
            } else {
                last = mid - 1;
            }
        }
        return -1;
    }

    public static void main(String[] args) {
        Scanner input = new Scanner(System.in);
        System.out.print("How many elements to add?: ");
        int n = input.nextInt();
        System.out.println("Enter the elements in ascending order: ");
        int[] arr = new int[n]; // sized to the input, not a fixed maximum
        for (int i = 0; i < n; i++) {
            arr[i] = input.nextInt();
        }
        System.out.println("Enter the element to search for: ");
        int key = input.nextInt();
        int index = binarySearch(arr, 0, n - 1, key); // search only the n elements that were read
        if (index >= 0) {
            System.out.println("Element is found at index: " + index);
        } else {
            System.out.println("Element is not found!");
        }
        input.close();
    }
}
