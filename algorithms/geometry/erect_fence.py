import math

def polar_coordinates(polar, point):
    """
    polar coordinates is a 2 dimensional coordinate system that locates a point using:
    - distance r from a certain polar point
    - an angle measured from a fixed ray
    """
    polar_x, polar_y = polar
    point_x, point_y = point #measure the polar angle considering the vertical ray 0,-1 as a reference
    dy = polar_y-point_y
    dx = point_x-polar_x

    r =  math.sqrt(dx**2 + dy**2)
    angle = math.atan2(dx, dy)
    return angle, -r

def polar_angle(polar, point):
    polar_x, polar_y = polar
    point_x, point_y = point
    dy = point_y - polar_y
    dx = polar_x - point_x

    return (math.atan2(dx, dy) + math.pi) % (2 * math.pi)

def distance(point1, point2):
    x1, y1 = point1
    x2, y2 = point2
    dx = x1 - x2
    dy = y1 - y2

    return math.sqrt(dx**2 + dy**2)

def projection(polar, point1, point2):
    x1, y1 = point1
    x2, y2 = point2
    px, py = polar

    #compute the coefficient of the line between point1 and point2 (ax + by + c = 0)
    a = y1 - y2
    b = x2 - x1
    c = x1 * y2 - x2 * y1

    #compute the projection of polar to the line between the 2 points
    return abs(a * px + b * py + c) / math.sqrt(a **2 + b ** 2)

def sort_trees(p0, min_angle):
    def _sort(p):
        angle, radius = polar_coordinates(p0, p)
        val = angle > min_angle
        return (angle, radius if angle > min_angle else -radius)

    return _sort

def erect_fence(trees: list):
    len_trees = len(trees)
    
    if len_trees < 3:
        return trees

    p0 = None
    min_tree = None

    #find the polar and the min tree (exluded the polar)
    for tree in trees:
        if p0 is None or (tree[0], tree[1]) < (p0[0], p0[1]):
            
            if (min_tree is None or (p0[1], -p0[0]) < (min_tree[1], -min_tree[0])):
                min_tree = p0

            p0 = tree

        elif tree != p0 and (min_tree is None or (tree[1], -tree[0]) < (min_tree[1], -min_tree[0])):
            min_tree = tree

    min_angle = polar_angle(p0, min_tree)  #compute min angle 
    trees.sort(key= sort_trees(p0, min_angle)) #sort trees in anti-clockwise order using their polar coordinates
    hull = [p0]

    # print(trees)

    for index in range(1, len_trees):
        tree = trees[index]

        while len(hull) > 2 and polar_angle(hull[-2], tree) -  polar_angle(hull[-2], hull[-1]) < 0: #if the new tree is rotated clockwise with respect to the prev prev tree pop the prev tree 
            hull.pop()

        hull.append(tree)

    return hull


if __name__ == "__main__":
    trees = [[1,1],[2,2],[2,0],[2,4],[3,3],[4,2]]
    trees = [[1,2],[2,2],[4,2]]
    trees = [[3,7],[4,3],[8,5],[7,8],[6,8],[11,10],[7,13],[4,13]]
    trees = [[3,0],[4,0],[5,0],[6,1],[7,2],[7,3],[7,4],[6,5],[5,5],[4,5],[3,5],[2,5],[1,4],[1,3],[1,2],[2,1],[4,2],[0,3]]
    trees = [[0, 0], [2, 2], [1, 1], [2, 4], [1, 2]]
    # trees = [[0,2],[1,1],[2,2],[2,4],[4,2],[3,3]]
    # trees = [[5,3],[7,5]]
    trees = [[0,0],[0,1],[0,2],[1,2],[2,2],[3,2],[3,1],[3,0],[2,0],[1,0],[1,1],[4,2]]
    trees = [[1,5]]
    trees = [[2,2],[2,0],[2,4],[3,3],[4,2]]
    print(erect_fence(trees))