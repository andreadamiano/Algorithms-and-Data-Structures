import math

def super_egg_drop(k, n): 
    if n == 0 or k == 0:
        return 0

    dp =  [[float("inf")] * (k+1) for _ in range(n+1)] #dp[i][j] represent the number of moves to know the find the optimal floor with  j eggs remaining and floor floors remaining

    #intialize dp
    for egg in range(1, k+1):
        dp[0][egg] = 0 #if the floor are 0 the steps are 0
        dp[1][egg] = 1 #if the floor are 1 the steps are 1

    for floor in range(1, n+1):
        dp[floor][1] = floor   #if we have only 1 remaingn egg we must jump one floor at a time

    #at every floor i have to simulate state transition when the egg breaks or not 
    for floor in range(2, n+1): #this represent the number of floor to be searched 
        for egg in range(2, k+1): #this represent the number of eggs remaining that can be dropped
            for step in range(1, floor+1):  #find the best next stepping floor to find the min floor with egg eggs remaining 
                #for every intermediate floor find the wost case scenario between stepping down to the step floor and the egg break and the egg doesnt break
                #if the egg doesnt break i will still have egg eggs and (floor-step) floors remaining to search
                #if the egg does break i will still have egg - 1 eggs and floor-1 flooars remaining to search
                #since all inner indices of the dp table will be less than egg and floor the dp vallues will be for sure the best steps for that indices
                #TODO: improve the search for the best inner step floor using binary search 
                dp[floor][egg] = min(dp[floor][egg], 1 + max(dp[step-1][egg-1], dp[floor-step][egg]))

    # return dp
    print(dp)
    return dp[n][k]


def super_egg_drop_binary(k, n): 
    if n == 0 or k == 0:
        return 0

    dp =  [[float("inf")] * (k+1) for _ in range(n+1)] #dp[i][j] represent the number of moves to know the find the optimal floor with  j eggs remaining and floor floors remaining

    #intialize dp
    for egg in range(1, k+1):
        dp[0][egg] = 0 #if the floors are 0 the required drop are 0
        dp[1][egg] = 1 #if the floors are 1 the required drop are 1

    for floor in range(1, n+1):
        dp[floor][1] = floor   #if we have only 1 remaingn egg we must jump one floor at a time

    #at every floor i have to simulate state transition when the egg breaks or not 
    for floor in range(2, n+1): #this represent the number of floor to be searched 
        for egg in range(2, k+1): #this represent the number of eggs remaining that can be dropped
            low, high = 1, floor
            best = float("inf")

            #find the best next stepping floor to find the min floor with egg eggs remaining 
            #the idea is to binary search for the best next stepping floor 
            #the best next stepping floor is the one that balance the break and survival subproblems 
            #as if the stepping floor increases:
            # - break subproblem cost increases, as more steps are required to check more floors below with one fewer egg
            # - survive subproblem cost decreases as less steps are required to check less floors above with the same eggs
            #and viceversa
            #it does that by minimazing the worst case remainig drops
            while low <= high:
                mid = (low + high) // 2
                break_case = dp[mid - 1][egg - 1]
                survive_case = dp[floor - mid][egg]

                worst = 1 + max(break_case, survive_case)
                if worst < best:
                    best = worst

                if break_case > survive_case:
                    high = mid - 1

                elif survive_case > break_case:
                    low = mid + 1

                else:
                    break

            # #once binary search has finished narrowing down the search space
            # #if we didnt' find the perfect balance point where survive = break, the two discrete functions (break and survive) crossed between floors
            # #therefore we must check the final boundary floors to pick the one with the lowest worst-case number of moves
            # for cand in (low - 1, low, high, high + 1):
            #     if 1 <= cand <= floor:
            #         worst = 1 + max(dp[cand - 1][egg - 1], dp[floor - cand][egg])
                    
            #         if worst < best:
            #             best = worst

            dp[floor][egg] = best

    # return dp
    print(dp)
    return dp[n][k]

def super_egg_drop_bu(k, n):
    cache = {}

    def dp(k, n):
        """
        Bottom up binary search of the best next jump
        """
        if n < 2:
            return max(n, 0)

        if k == 1:
            return n

        if (k, n) in cache:
            return cache[(k, n)]

        high = n
        low = 1
        min_cost = float("inf")

        while low <= high: 
            middle = (high + low) // 2
            survive_case = dp(k, n-middle)
            break_case = dp(k-1, middle-1)

            cost = 1 + max(survive_case, break_case)
            min_cost = min(min_cost, cost)

            if break_case > survive_case:
                high = middle - 1
            
            else: 
                low = middle + 1

        cache[(k, n)] = min_cost
        return min_cost
    
    return dp(k, n)


if __name__ == "__main__":
    k=1
    n=2

    k=2
    n=6

    k=3
    n=14

    k=2
    n=2

    k=1
    n=3
    
    # print(super_egg_drop(k, n))
    # print(super_egg_drop_binary(k, n))
    print(super_egg_drop_bu(k, n))