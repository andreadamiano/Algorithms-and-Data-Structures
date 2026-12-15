def check_record_bu(n):
    """Top-down solution"""
    memo = [[[-1 for _ in range(3)] for _ in range(2)] for _ in range(n) ] #memo[day][count_a][count_l] 
    MOD: int = 10**9 + 7
     
    def dp(day, curr_a, curr_l):
        if day == n:
            return 1
        
        if memo[day][curr_a][curr_l] != -1:
            return memo[day][curr_a][curr_l] 
        
        #explore A, P, L the number of valid state transitions
        with_a_next = dp(day +1, curr_a +1, 0) if curr_a < 1 else 0
        with_p_next = dp(day+1, curr_a, 0)
        with_l_next = 0 if curr_l == 2 else dp(day+1, curr_a, curr_l+1)
        total = (with_a_next + with_p_next + with_l_next) % MOD
        memo[day][curr_a][curr_l] = total 
        return total
    
    return dp(0, 0, 0)

def check_record(n):
    """Bottom-up solution"""
    MOD = 1000000007

    dp_last: list[list[int]] = [[0 for _ in range(3)] for _ in range(2)]  #previous state dp[i][j] represent the number of student record for a combination of A and consecutives L
    dp_current: list[list[int]] = [[0 for _ in range(3)] for _ in range(2)]  #current state 
    dp_last[0][0] = 1  #1 single valid solution

    for _ in range(n): #iterate over all possible day and explore all possible state transitions
        for count_a in range(2):
            for count_l in range(3):
                #P transition (consecutive L reset)
                dp_current[count_a][0] = (dp_current[count_a][0] + dp_last[count_a][count_l]) % MOD
                #A transition (total A increases)
                if count_a == 0:
                    dp_current[count_a + 1][0] = (dp_current[count_a + 1][0] + dp_last[count_a][count_l]) % MOD
                #L transition (a transition can only happens if the consecutive L is < 2)
                if count_l < 2:
                    dp_current[count_a][count_l + 1] = (dp_current[count_a][count_l + 1] + dp_last[count_a][count_l]) % MOD
        
        dp_last = dp_current  #make the current dp the last dp
        dp_current = [[0 for _ in range(3)] for _ in range(2)]  #reset current dp table

    # Sum up the counts for all combinations of length 'n' with different count_a and count_l.
    res: int = sum(dp_last[count_a][count_l] for count_a in range(2) for count_l in range(3)) % MOD

    return res

if __name__ == "__main__":
    n = 2
    print(check_record(n))
    print(check_record_bu(n))