def prep(nums, k):
    """Get best subsequence"""
    drop = len(nums) - k
    out = []  #monotonic decreasing stack of length k
    for num in nums:
        while drop and out and num > out[-1]:
            out.pop()
            drop -= 1
        out.append(num)
    return out[:k]

def merge(a, b):
    out = []
    i = j = 0

    while i < len(a) and j < len(b):
        #compare subarrays lexicographically instead of comparing single numbers 
        #this allow that the highest digit always surfaces as early as possible making the absolute highest number
        if a[i:] > b[j:]:  
            out.append(a[i])
            i += 1
        else:
            out.append(b[j])
            j+=1

    out.extend(a[i:])
    out.extend(b[j:])
    return out


def max_number(nums1, nums2, k):
    """
    Create the max number of length k from digits of the 2 numbers
    """
    print([merge(prep(nums1, i), prep(nums2, k-i)) for i in range(k+1) if i <= len(nums1) and k-i <= len(nums2)])

    return max(merge(prep(nums1, i), prep(nums2, k-i)) for i in range(k+1) if i <= len(nums1) and k-i <= len(nums2))  # (for _ in range()) syntax builds a generator



if __name__ == "__main__":
    nums1 = [3,4,6,5]
    nums2 = [9,1,2,5,8,3]
    k = 5

    out = prep(nums2, 3)
    print(out)

    result = max_number(nums1, nums2, k)
    print(result)
