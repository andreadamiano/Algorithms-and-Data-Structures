def stamp_grid(grid, stampHeight, stampWidth): 
    grid_height = len(grid)
    grid_width = len(grid[0])
    target = stampWidth * stampHeight
    running_count = [[0] * (grid_width + 1) for _ in range(grid_height + 1)]
    runing_placed = [[0] * (grid_width + 2) for _ in range(grid_height+2)]
    
    #precompute the bottom-right running count of empty cells 
    #every cell of the 2d grid stores the number of empty cells from that cell to the top left corner
    for row in range(1, grid_height+1):
        for col in range(1, grid_width+1): 
            up = running_count[row-1][col]
            up_left = running_count[row-1][col-1]
            left = running_count[row][col-1]

            if not grid[row-1][col-1]: 
                running_count[row][col] = left + 1 + up - up_left 
            else:
                running_count[row][col] = left + up - up_left 

    for row in running_count:
        print(row)

    #try to fit a stamp
    n_tiles = 0
    for row in range(stampHeight, grid_height+1):
        for col in range(stampWidth, grid_width+1): 
            #use the precomputed 2d running count to check if the stamp fit position the bottom right corner in the current cell 
            count = running_count[row][col] - running_count[row-stampHeight][col] - running_count[row][col-stampWidth] + running_count[row-stampHeight][col-stampWidth]
            if count >= target: 
                #the idea behind is to flood the 2d array space
                #the bottom right corner is 1 again otherwise at the interseption the flooded number would be -2 (-1 + -1)
                runing_placed[row+1][col+1] += 1 
                runing_placed[row-stampHeight+1][col+1] += -1 
                runing_placed[row+1][col-stampWidth+1] += -1 
                runing_placed[row-stampHeight+1][col-stampWidth+1] += 1 
            
    print()
    for row in runing_placed:
        print(row)

    print(n_tiles)

    #on the first iteration we slide a vertical kernel on the 2d running count
    for row in range(1, grid_height+2):
        for col in range(1, grid_width+2): 
            runing_placed[row][col] += runing_placed[row][col-1]

    print()
    for row in runing_placed:
        print(row)

    #on the second iteration we slide an horizontal kernel on the 2d running count
    for row in range(1, grid_height+2):
        for col in range(1, grid_width+2): 
            runing_placed[row][col] += runing_placed[row-1][col]

    
    print()
    for row in runing_placed:
        print(row)

    #check result
    for row in range(1, grid_height+1):
        for col in range(1, grid_width+1): 
            if not runing_placed[row][col] and not grid[row-1][col-1]:
                return False

    return True

if __name__ == "__main__":
    # grid = [[1,0,0,0],[1,0,0,0],[1,0,0,0],[1,0,0,0],[1,0,0,0]]
    # stampHeight = 4
    # stampWidth = 3

    # grid = [[1,0,0,0],[0,1,0,0],[0,0,1,0],[0,0,0,1]]
    # stampHeight = 2
    # stampWidth = 2

    # grid = [[0,0,0,0,0,0,0,0],[0,0,0,0,0,0,0,0],[0,0,0,0,0,0,0,0],[0,0,0,0,0,0,0,0],[0,0,0,0,0,0,0,0],[0,0,0,0,0,0,0,0]]
    # stampHeight = 1
    # stampWidth = 5

    grid = [[0,0,0,0,0],[0,0,0,0,0],[0,0,1,0,0],[0,0,0,0,1],[0,0,0,1,1]]
    stampHeight = 2
    stampWidth = 2

    print(stamp_grid(grid, stampHeight, stampWidth))