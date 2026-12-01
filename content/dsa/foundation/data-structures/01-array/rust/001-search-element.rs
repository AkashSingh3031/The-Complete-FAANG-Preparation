// Linear search: return the index of the first element equal to `x`, or None.
// Time O(n), space O(1).
fn search(arr: &[i32], x: i32) -> Option<usize> {
    arr.iter().position(|&value| value == x)
}

fn main() {
    let arr = [20, 5, 7, 25];
    match search(&arr, 5) {
        Some(index) => println!("Searched Index = {}", index),
        None => println!("Searched Index = -1"),
    }
    assert_eq!(search(&arr, 5), Some(1));
    assert_eq!(search(&arr, 20), Some(0));
    assert_eq!(search(&arr, 99), None);
    assert_eq!(search(&[], 1), None);
}
