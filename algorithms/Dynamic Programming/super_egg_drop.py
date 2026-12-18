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
    for floor in range(2, n+1): #this represent the number of floor remaining to be searched 
        for egg in range(2, k+1):
            for step in range(1, floor+1): 
                #for every intermediate floor find the wost case scenario between stepping down to the step floor and the egg break and the egg doesnt break
                #if the egg doesnt break i will still have egg eggs and floor-step floors remaining to search
                #if the egg does break i will still have egg - 1 eggs and floor-1 flooars remaining to search
                #since all inner indices of the dp table will be less than egg and floor the dp vallues will be for sure the best steps for that indices
                #TODO: improve the search for the best inner step floor using binary search 
                dp[floor][egg] = min(dp[floor][egg], 1 + max(dp[step-1][egg-1], dp[floor-step][egg]))

    # return dp
    print(dp)
    return dp[n][k]


if __name__ == "__main__":
    k=1
    n=2

    k=2
    n=6

    # k=3
    # n=14

    # k=2
    # n=2
    
    print(super_egg_drop(k, n))