import heapq

def maximize_capital(k, w, profits, capital):
    
    n = len(profits)
    projects = [(capital[i], profits[i]) for i in range(n)]
    projects.sort() #sorting allow to scan the projects from the least expensive to the most expensive, this allow to find efficiently only the projects that are affordable with the current budget
    max_heap = []
    i = 0
    for _ in range(k):
        while i < n and projects[i][0] <= w: 
            heapq.heappush(max_heap, -projects[i][1])  #among the affordable projects keep a max heap sorted by profit
            i += 1

        if not max_heap:
            break
        
        #whenever making a greedy choice ask a questions:
        #does choosing the local optimum choice now limit future choices
        #the greedy choice in this case is to choose first the projects that yield the most profits
        w -= heapq.heappop(max_heap) 

    return w



if __name__ == "__main__":
    # k = 1
    # w = 0 
    # profits = [1,2,3] 
    # capital = [1,1,2]

    k = 3 
    w = 0 
    profits = [1,2,3] 
    capital = [0,1,2]

    print(maximize_capital(k, w, profits, capital))