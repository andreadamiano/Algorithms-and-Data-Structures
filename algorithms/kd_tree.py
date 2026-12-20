import numpy as np
import cv2 as cv 
from argparse import ArgumentParser

class Node: 
    def __init__(self, elements = None, parent = None, right = None, left = None, median = None, dimension = None):
        self.elements = elements
        self.parent = parent
        self.median = median
        self.dimension = dimension
        self.right = right
        self.left = left

class KdTree:
    """
    Binary tree for n dimensional points
    """
    def __init__(self, dimensions, max_bucket = 15): 
        self.dimensions = dimensions
        self.max_bucket = max_bucket
        self.data = None
        self.root = Node()

    def _split(self, indices, node, level = 0):

        if len(indices) <= self.max_bucket:
            node.elements = indices #store indices at the leaf node
            return

        dimension =  level % self.dimensions
        dimension_col = self.data[indices, dimension]     
        median = np.median(dimension_col)
        left = indices[dimension_col <= median] #indices corresponding to the mask of shape (n,)
        right = indices[dimension_col > median]

        #split array
        node.left = Node(parent = node)
        node.right = Node(parent = node)

        #prevent infinite recursion in case the median is not able to split the elements
        if len(left) == 0 or len(right) == 0:
            node.elements = indices
            return

        node.median = median
        node.dimension = dimension
        
        #recurse
        self._split(left, node.left, level+1)
        self._split(right, node.right, level+1)

    def split(self, data):
        arr = np.asarray(data, dtype=float) if not isinstance(data, np.ndarray) else data #convert data into a numpy array

        if arr.ndim > 2:
            arr = arr.reshape(-1, arr.shape[-1])
        
        self.data = arr        
        indices = np.arange(len(self.data))
        self._split(indices, self.root)

    def find(self, point):
        curr_node = self.root
        level = 0

        while curr_node.median is not None:
            dimension = curr_node.dimension

            if point[dimension] <= curr_node.median:
                curr_node = curr_node.left

            else:
                curr_node = curr_node.right

            level += 1

        return self.data[curr_node.elements]

if __name__ == "__main__":
    # kd_tree = KdTree(3, 1)
    # data = [
    #     (1.0, 2.0, 3.0),
    #     (-1.5, 4.2, 0.75),
    #     (2.5, -3.0, 1.25),
    #     (-4.0, -2.5, 6.0),
    #     (5.5, 1.2, -3.4),
    #     (-0.5, -0.5, -0.5),
    #     (7.0, -6.25, -1.8),
    #     (0.25, 8.5, 2.75),
    #     (-8.0, 3.5, -5.2),
    #     (4.75, -1.75, 9.0),
    # ]
    # kd_tree.split(data)
    # print(kd_tree.find([-1.0, 2.0, 3.0]))

    parser = ArgumentParser()
    parser.add_argument("-i", "--image", required=False)
    args = parser.parse_args()

    #load image 
    path = args.i if args.image else "/home/andrea/Pictures/snow.jpg"
    image = cv.imread(path)
    lab_image = cv.cvtColor(image, cv.COLOR_BGR2LAB)

    kd_tree = KdTree(3, 15)
    kd_tree.split(lab_image)
    print(kd_tree.find([1.0, 2.0, 3.0]))