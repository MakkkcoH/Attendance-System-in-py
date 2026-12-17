"""Our own Merge Sort for the attendance rating."""


def comes_first(left, right):
    """Higher percent goes first. If equal, fewer lates goes first."""
    if left["percent"] != right["percent"]:
        return left["percent"] > right["percent"]
    return left["Late"] <= right["Late"]


def merge(left, right):
    """Join two sorted lists into one sorted list."""
    result = []
    i = 0
    j = 0
    while i < len(left) and j < len(right):
        if comes_first(left[i], right[j]):
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    result.extend(left[i:])
    result.extend(right[j:])
    return result


def merge_sort(rows):
    """Return a new sorted list. Time O(n log n), space O(n)."""
    if len(rows) <= 1:  # base case
        return rows[:]
    middle = len(rows) // 2
    left = merge_sort(rows[:middle])
    right = merge_sort(rows[middle:])
    return merge(left, right)
