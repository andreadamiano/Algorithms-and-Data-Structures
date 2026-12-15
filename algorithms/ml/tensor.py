from __future__ import annotations
from asyncio import sleep
from unittest import result
from typing import Callable
import numpy as np
import sys

class Tensor:
    def __init__(self, data, dtype = np.float32, requires_grad = True):
        if isinstance(data, Tensor):
            data = data.data

        elif isinstance(data, (list, tuple)) and len(data) > 0 and isinstance(data[0], Tensor):
            data = np.stack([t.data for t in data])

        self.data = np.array(data, dtype=dtype) #wrap data into numpy objects 
        self.shape = self.data.shape
        self.size = self.data.size
        self.requires_grad = requires_grad
        self.dtype = dtype
        self.grad = 0.0
        self.parents = [] #parent tensors in the computational graph
        self._backward: Callable = lambda : None

    def _unbroadcast(self, grad: np, target_shape):
        """
        Restore tensor grad to the target shape, since operation may need to broadcast certain dimensions of the input tensor.
        From the chain rule: dL/dx = sum(dL/dzm * dzm/dx)
        """ 
        if not isinstance(grad, np.ndarray):
            return grad

        #collapse the outermost dimensions to get the desired number of dimension
        while  len(grad.shape) > len(target_shape): 
            grad = grad.sum(axis=0)

        #sum dimensions with size 1 to get the desired shape
        for axis, dim in enumerate(target_shape):
            if dim == 1:
                grad = grad.sum(axis=axis, keepdims=True) 

        return grad.reshape(target_shape) #reshape to ensure the unbroadcasted grad has the same shape as desired

    def __add__(self, other):
        """
        Add 1 tensors with another tensor (or a scalar) element wise, while supporting broadcasting.
        """

        if isinstance(other, Tensor):
            requires_grad = self.requires_grad or other.requires_grad
            dtype = np.promote_types(self.dtype, other.dtype) #get the smallest data type that allow to represent both values
            out = Tensor(self.data + other.data, dtype=dtype, requires_grad=requires_grad) #numpy will handle broadscasting

            def _backward(): 
                #formula: dL/da = dL/dout * dout/da
                #where:
                #dL/dout: the gradient flowing from downstream (adjoint), it measures how much the final loss changes with respect to the node's output 
                #dout/da and dout/db: the local gradient, where out measures how much the output of the current node changes if we change the input
                #   d(a + b)/da = 1
                #   d(a + b)/db = 1
                #L represent the loss function (composed of many smaller functions bulding the compotuational grapph)
                #out is the output of the current node 
          
                if self.requires_grad:
                    self.grad += self._unbroadcast(out.grad, self.shape)

                if other.requires_grad:
                    other.grad += self._unbroadcast(out.grad, other.shape)

            out._backward = _backward
            
            #keep track of the computational graph
            out.parents.extend([self, other])

        else: 
            requires_grad = self.requires_grad 
            dtype = np.promote_types(self.dtype, np.asarray(other).dtype) #get the smallest data type that allow to represent both values
            out = Tensor(self.data + other, dtype=dtype, requires_grad=requires_grad) #numpy will handle broadscasting

            def _backward(): 
                if self.requires_grad:
                    self.grad += self._unbroadcast(out.grad, self.shape)

            out._backward = _backward
            
            #keep track of the computational graph
            out.parents.append(self)
            
        return out

    def __radd__(self, other):
        """
        This dunder method gets called when __add__ return NotImplemented and calls other.__radd__(self). In this case self is the Tensor and other the scalar. 
        Add a scalar by a tensor element wise, while supporting broadcasting.
        """
        requires_grad = self.requires_grad 
        dtype = np.promote_types(self.dtype, np.asarray(other).dtype) #get the smallest data type that allow to represent both values
        out = Tensor(other + self.data, dtype=dtype, requires_grad=requires_grad) #numpy will handle broadscasting

        def _backward(): 
            if self.requires_grad:
                self.grad += self._unbroadcast(out.grad, self.shape)

        out._backward = _backward
        
        #keep track of the computational graph
        out.parents.append(self)
        return out

    def __sub__(self, other):
        """
        Subtract 1 tensors with another tensor (or a scalar) element wise, while supporting broadcasting.
        """

        if isinstance(other, Tensor):
            requires_grad = self.requires_grad or other.requires_grad
            dtype = np.promote_types(self.dtype, other.dtype) #get the smallest data type that allow to represent both values
            out = Tensor(self.data - other.data, dtype=dtype, requires_grad=requires_grad) #numpy will handle broadscasting

            def _backward(): 
                #formula: dL/da = dL/dout * dout/da
                #where:
                #dL/dout: the gradient flowing from downstream (adjoint), it measures how much the final loss changes with respect to the node's output 
                #dout/da and dout/db: the local gradient, where out measures how much the output of the current node changes if we change the input
                #   d(a - b)/da = 1
                #   d(a - b)/db = -1
                #L represent the loss function (which is compose of many smaller functions bulding the compotuational grapph)
                #out is the output of the current node 
          
                if self.requires_grad:
                    self.grad += self._unbroadcast(out.grad, self.shape)

                if other.requires_grad:
                    other.grad += self._unbroadcast(-out.grad, other.shape)

            out._backward = _backward
            
            #keep track of the computational graph
            out.parents.extend([self, other])

        else: 
            requires_grad = self.requires_grad 
            dtype = np.promote_types(self.dtype, np.asarray(other).dtype) #get the smallest data type that allow to represent both values
            out = Tensor(self.data - other, dtype=dtype, requires_grad=requires_grad) #numpy will handle broadscasting

            def _backward(): 
                if self.requires_grad:
                    self.grad += self._unbroadcast(out.grad, self.shape)

            out._backward = _backward
            
            #keep track of the computational graph
            out.parents.append(self)
            
        return out

    def __rsub__(self, other):
        """
        This dunder method gets called when __sub__ return NotImplemented and calls other.__rsub__(self). In this case self is the Tensor and other the scalar. 
        Subtract a scalar by a tensor element wise, while supporting broadcasting.
        """
        requires_grad = self.requires_grad 
        dtype = np.promote_types(self.dtype, np.asarray(other).dtype) #get the smallest data type that allow to represent both values
        out = Tensor(other - self.data, dtype=dtype, requires_grad=requires_grad) #numpy will handle broadscasting

        def _backward(): 
            if self.requires_grad:
                self.grad += self._unbroadcast(-out.grad, self.shape)

        out._backward = _backward
        
        #keep track of the computational graph
        out.parents.append(self)
        return out

    def __mul__(self, other):
        """
        Multiply 1 tensors with another tensor (or a scalar) element wise, while supporting broadcasting.
        """

        if isinstance(other, Tensor):
            requires_grad = self.requires_grad or other.requires_grad
            dtype = np.promote_types(self.dtype, other.dtype) #get the smallest data type that allow to represent both values
            out = Tensor(self.data * other.data, dtype=dtype, requires_grad=requires_grad) #numpy will handle broadscasting

            def _backward(): 
                #formula: dL/da = dL/dout * dout/da
                #where:
                #dL/dout: the gradient flowing from downstream (adjoint), it measures how much the final loss changes with respect to the node's output 
                #dout/da and dout/db: the local gradient, where out measures how much the output of the current node changes if we change the input
                #   d(a * b)/da = a
                #   d(a * b)/db = b
                #L represent the loss function (which is compose of many smaller functions bulding the compotuational grapph)
                #out is the output of the current node 

                if self.requires_grad:
                    self.grad += self._unbroadcast(out.grad * other.data, self.shape)

                if other.requires_grad:
                    other.grad += self._unbroadcast(out.grad * self.data, other.shape)

            out._backward = _backward
            
            #keep track of the computational graph
            out.parents.extend([self, other])

        else: 
            requires_grad = self.requires_grad 
            dtype = np.promote_types(self.dtype, np.asarray(other).dtype) #get the smallest data type that allow to represent both values
            out = Tensor(self.data * other, dtype=dtype, requires_grad=requires_grad) #numpy will handle broadscasting

            def _backward(): 
                if self.requires_grad:
                    self.grad += self._unbroadcast(out.grad * other, self.shape)

            out._backward = _backward
            
            #keep track of the computational graph
            out.parents.append(self)
            
        return out

    def __rmul__(self, other):
        """
        This dunder method gets called when __mul__ return NotImplemented and calls other.__rmul__(self). In this case self is the Tensor and other the scalar. 
        Multiply a scalar by a tensor element wise, while supporting broadcasting.
        """
        requires_grad = self.requires_grad 
        dtype = np.promote_types(self.dtype, np.asarray(other).dtype) #get the smallest data type that allow to represent both values
        out = Tensor(other * self.data, dtype=dtype, requires_grad=requires_grad) #numpy will handle broadscasting

        def _backward(): 
            if self.requires_grad:
                self.grad += self._unbroadcast(out.grad * other, self.shape)

        out._backward = _backward
        
        #keep track of the computational graph
        out.parents.append(self)
        return out

    def __truediv__(self, other):
        """
        Divide 1 tensors with another tensor (or a scalar) element wise, while supporting broadcasting.
        """

        if isinstance(other, Tensor):
            requires_grad = self.requires_grad or other.requires_grad
            dtype = np.promote_types(self.dtype, other.dtype) #get the smallest data type that allow to represent both values
            out = Tensor(self.data / other.data, dtype=dtype, requires_grad=requires_grad) #numpy will handle broadscasting

            def _backward(): 
                #formula: dL/da = dL/dout * dout/da
                #where:
                #dL/dout: the gradient flowing from downstream (adjoint), it measures how much the final loss changes with respect to the node's output 
                #dout/da and dout/db: the local gradient, where out measures how much the output of the current node changes if we change the input
                #   d(a / b)/da = 1/b
                #   d(a / b)/db = a/b**2
                #L represent the loss function (which is compose of many smaller functions bulding the compotuational grapph)
                #out is the output of the current node 

                if self.requires_grad:
                    self.grad += self._unbroadcast(out.grad / other.data, self.shape)

                if other.requires_grad:
                    other.grad += self._unbroadcast(-out.grad * self.data / (other.data**2), other.shape)

            out._backward = _backward
            
            #keep track of the computational graph
            out.parents.extend([self, other])

        else: 
            requires_grad = self.requires_grad 
            dtype = np.promote_types(self.dtype, np.asarray(other).dtype) #get the smallest data type that allow to represent both values
            out = Tensor(self.data / other, dtype=dtype, requires_grad=requires_grad) #numpy will handle broadscasting

            def _backward(): 
                if self.requires_grad:
                    self.grad += self._unbroadcast(out.grad / other, self.shape)

            out._backward = _backward
            
            #keep track of the computational graph
            out.parents.append(self)
            
        return out

    def __rtruediv__(self, other):
        """
        This dunder method gets called when __truediv__ return NotImplemented and calls other.__rtruediv__(self). In this case self is the Tensor and other the scalar. 
        Divide a scalar by a tensor element wise, while supporting broadcasting.
        """
        requires_grad = self.requires_grad 
        dtype = np.promote_types(self.dtype, np.asarray(other).dtype) #get the smallest data type that allow to represent both values
        out = Tensor(other / self.data, dtype=dtype, requires_grad=requires_grad) #numpy will handle broadscasting

        def _backward(): 
            if self.requires_grad:
                self.grad += self._unbroadcast(-out.grad * other / (self.data**2), self.shape)

        out._backward = _backward
        
        #keep track of the computational graph
        out.parents.append(self)
        return out

    def _validate_matmul(self, other):
        if not isinstance(other, Tensor):
            raise Exception(f"Expected tensor for matrix multiplication, got {type(other)}")

        self_inner = self.shape[-1]
        other_inner = self.shape[-2] if len(other.shape) > 2 else other.shape[-1]  #the other dimensions on the left are treated as batch dimensions 
        
        #shape validation: inner shapes should match
        #allow 1d vector to be multiplied as numpy will handle broadcasting
        if self_inner != other_inner: 
            raise Exception(f"Cannot perform matri mulitplication: {self.data} @ {other.data}, since inner dimensions doesnt match: {self.shape[-1]} != {other.shape[-2]}")

    def __matmul__(self, other: Tensor):
        """
        Matrix multiplication between 2 tensors
        """
        self._validate_matmul(other)
        requires_grad = self.requires_grad or other.requires_grad
        dtype = np.promote_types(self.dtype, np.asarray(other).dtype) #get the smallest data type that allow to represent both values
        result = np.matmul(self.data, other.data)
        out =  Tensor(result, requires_grad=requires_grad, dtype=dtype)

        def _backward(): 
            #formula: dL/da = dL/dout * dout/da
            #where:
            #dL/dout: the gradient flowing from downstream (adjoint), with shape (..., m, p), it measures how much the final loss L changes with respect to each entry of out
            #dout/da and dout/db: the local gradient, where out measures how much the output of the current node changes if we change the input
            #out: C = A @ B 
            #dout/da: dL/dA_{ik} = sum_{j=1}^{p} (dL/dC_{ij}) * (dC_{ij}/dA_{ik}) = sum_{j=1}^{p} (dL/dC_{ij} * B_kj) (since dC_{ij}/dA_{ik} = d(A_ik * B_kj)/dA_ik = B_kj)
            #dout/db: dL/dB_{kj} = sum_{i=1}^{m} (dL/dC_{ij}) * (dC_{ij}/dB_{kj}) = sum_{j=1}^{p} (dL/dC_{ij} * A_ik) (since dC_{ij}/dB_{kj} = d(A_ik * B_kj)/dA_jk = A_ik)
            #   dL/da = dL/dout @ B^T   
            #   dL/db = A^T @ dL/dout
            #L represents the loss function (composed of smaller operations building the computational graph)
            #out is the output of the current node 
            if self.requires_grad:

                if out.grad.ndim == 0: #out is a scalar
                    grad_self = out.grad * other.data

                elif self.data.ndim >= 2 and other.data.ndim == 1: #out is a 1D vector since numpy broadcast self @ other and strip the trailing dimension
                    grad_self = out.grad[..., None] * other.data[None, :] #identical to (..., m, 1) @ (1, n)

                else:
                    other_data = np.swapaxes(other.data, -1, -2) if other.data.ndim >= 2 else other.data #instead of using .T which wouild also swap outer dimension for tensor with more then 2 dimension, swap only the first 2 dimensions 
                    grad_self = np.matmul(out.grad, other_data)

                self.grad += self._unbroadcast(grad_self, self.shape) #remove any brodcaat from the gradient to ensure it has the same shape of self tensor

            if other.requires_grad:

                if out.grad.ndim == 0:
                    grad_other =  self.data * out.grad

                elif other.data.ndim >= 2 and self.data.ndim == 1: #out is a 1D vector since numpy broadcast self @ other and strip the trailing dimension
                    grad_other =  self.data[..., None] * out.grad[None, :] #identical to (..., m, 1) @ (1, n)

                else:
                    self_data = np.swapaxes(self.data, -1, -2) if self.data.ndim >= 2 else self.data #instead of using .T which wouild also swap outer dimension for tensor with more then 2 dimension, swap only the first 2 dimensions 
                    grad_other = np.matmul(self_data, out.grad)

                other.grad += self._unbroadcast(grad_other, other.shape) #remove any brodcaat from the gradient to ensure it has the same shape of self tensor

        out._backward = _backward

        #keep track of the computational graph
        out.parents.extend([self, other])
        return out 

    def matmul(self, other):
        """
        Alias for __matmul__
        """
        return self.__matmul__(other)
    
    def reshape(self, *shape):
        """Reshape the tensor to new dimensions"""
        if len(shape) == 1 and isinstance(shape[0], (tuple, list)):
            new_shape = tuple(shape[0])

        else:
            new_shape = shape
        
        
        #handle -1 for automatic dimension inference
        if -1 in new_shape:
            #first compute the known dimension provided as input 
            known_size = 1
            unknown_index = new_shape.index(-1) #get the index of the -1 value in the new shape provided

            for index, dimension in enumerate(new_shape):
                if index != unknown_index:
                    known_size *= dimension

            unkown_dimension = self.size // known_size
            new_shape = list(new_shape)
            new_shape[unknown_index] = unkown_dimension
            new_shape = tuple(new_shape)

        #validation
        if np.prod(new_shape) != self.size:
            raise Exception(f"Cannot reshape {self.shape} into {new_shape}, element count mismatch")
        
        reshaped_data = np.reshape(self.data, new_shape)
        return Tensor(reshaped_data, dtype=self.dtype, requires_grad=self.requires_grad)
    
    def sum(self, axis = None, keepdims = False):
        """Sum tensor along the specified axis"""
        result = np.sum(self.data, axis=axis, keepdims=keepdims)
        out = Tensor(result, dtype=self.dtype, requires_grad=self.requires_grad)

        def _backward(): 
            if self.requires_grad: 
                if not keepdims and axis: #expand the data shape first and then brodcast 
                    axes = (axis,) if isinstance(axis, int) else tuple(axis) #convert axis into a tuple
                    axes = {ax % self.data.ndim for ax in axes} #normalize data to handle negative axis
                    shape = {1 if dim in axes else dim  for dim in self.data.shape} 
                    np.expand_dims(out.grad, shape) #expand the shape before broadcasting
                    
                self.grad += np.broadcast_to(out.grad, self.shape) #accumulate the incoming gradient broadcasted back to the original shape
        
        out._backward = _backward
        
        #keep track of the computational graph
        out.parents.append(self)
        return out
    
    def mean(self, axis = None, keepdims = False):
        """Sum tensor along the specified axis"""
        result = np.mean(self.data, axis=axis, keepdims=keepdims)
        out = Tensor(result, dtype=self.dtype, requires_grad=self.requires_grad)

        def _backward(): 
            if self.requires_grad: 
                if not keepdims and axis: #expand the data shape first and then brodcast 
                    axes = (axis,) if isinstance(axis, int) else tuple(axis) #convert axis into a tuple
                    axes = {ax % self.data.ndim for ax in axes} #normalize data to handle negative axis
                    shape = {1 if dim in axes else dim  for dim in self.data.shape} 
                    np.expand_dims(out.grad, shape) #expand the shape before broadcasting
                    
                self.grad += np.broadcast_to(out.grad, self.shape) #accumulate the incoming gradient broadcasted back to the original shape
        
        out._backward = _backward
        
        #keep track of the computational graph
        out.parents.append(self)
        return out

    def sigmoid(self):
        """
        Maps any real number to a range (0,1) it allows probability estimation and binary decision
        """
        z = np.exp(-np.abs(self.data)) #since the exponent is always <= 0 z cannot overflow 
        result = np.where(self.data >= 0, 1.0 / (1.0 + z), z / (1.0 + z)) #for x >= 0 use 1 / (1 + z) for x < 0 use z / (1 + z)
        out = Tensor(data=result, dtype=self.dtype, requires_grad=self.requires_grad)

        def _backward(): 
            #formula: dL/da = dL/dout * dout/da
            #where:
            #dL/dout: the gradient flowing from downstream (adjoint), it measures how much the final loss changes with respect to the node's output 
            #dout/da and dout/db: the local gradient, where out measures how much the output of the current node changes if we change the input
            #   d(s(x))/da = s(x) * (1 - s(x))  (the sigmoid function is an elementwise operation)
            #L represent the loss function (which is compose of many smaller functions bulding the compotuational grapph)
            #out is the output of the current node 
            
            if self.requires_grad: 
                self_grad = out.data * (1.0 - out.data)
                self.grad += self._unbroadcast(out.grad * self_grad, self.shape)

        out._backward = _backward
        
        #keep track of the computational graph
        out.parents.append(self)
        return out

    def relu(self):
        """
        It clamps negative values to zero while passing positive values unchanged. 
        """
        result = np.maximum(self.data, 0) #simd clamping
        out = Tensor(data=result, dtype=self.dtype, requires_grad=self.requires_grad)

        def _backward(): 
            #formula: dL/da = dL/dout * dout/da
            #where:
            #dL/dout: the gradient flowing from downstream (adjoint), it measures how much the final loss changes with respect to the node's output 
            #dout/da and dout/db: the local gradient, where out measures how much the output of the current node changes if we change the input
            #   d(relu(x))/da = 1 for x > 0, 0 for x < 0 (the relu function is an elementwise operation)
            #L represent the loss function (which is compose of many smaller functions bulding the compotuational grapph)
            #out is the output of the current node 
            
            if self.requires_grad: 
                self_grad = (self.data > 0)
                self.grad += self._unbroadcast(out.grad * self_grad, self.shape)

        out._backward = _backward
        
        #keep track of the computational graph
        out.parents.append(self)
        return out

    def tanh(self):
        """
        Rescales the sigmoid curve to a range (-1, 1) centered around the (0,0).
        Unlike the sigmoid function that ouput stricly positive values, tanh outputs have zero mean preserving gradient balance across intermediate layers. 
        """
        result = np.tanh(self.data)
        out = Tensor(data=result, dtype=self.dtype, requires_grad=self.requires_grad)

        def _backward(): 
            #formula: dL/da = dL/dout * dout/da
            #where:
            #dL/dout: the gradient flowing from downstream (adjoint), it measures how much the final loss changes with respect to the node's output 
            #dout/da and dout/db: the local gradient, where out measures how much the output of the current node changes if we change the input
            #   d(tanh(x))/da = 1 - tanh(x)**2
            #L represent the loss function (which is compose of many smaller functions bulding the compotuational grapph)
            #out is the output of the current node 
            
            if self.requires_grad: 
                self_grad = 1.0 - out.data ** 2
                self.grad += self._unbroadcast(out.grad * self_grad, self.shape)

        out._backward = _backward
        
        #keep track of the computational graph
        out.parents.append(self)
        return out

    def gelu(self):
        """
        It's a smooth (probabilistically motivated) alternative to the relu function which is commonly adopted across modern transformer architectures.
        It weight inputs by their standard normal cumulative distribution. 
        Unlike the relu's sharp non-differentiable hinge at x=0, gelu provide a smoooth non zero gradient everywhere. 
        gelu(x) = x * Phi(x) = 0.5 * x * (1 + erf(x / sqrt(2)))
        2 common approximations are: 
        - tanh approximation:
            gelu(x) ≈ 0.5 * x * (1 + tanh(sqrt(2 / pi) * (x + 0.044715 * x^3)))
        - logistic sigmoid approximation:
            gelu(x) ≈ x * sigmoid(1.702 * x)
        """
        x = 1.702 * self.data
        z = np.exp(-np.abs(x)) #since the exponent is always <= 0 z cannot overflow 
        sigmoid = np.where(z >= 0, 1.0 / (1.0 + z), z / (1.0 + z)) #for x >= 0 use 1 / (1 + z) for x < 0 use z / (1 + z)
        result = self.data * sigmoid 
        out = Tensor(data=result, dtype=self.dtype, requires_grad=self.requires_grad)

        def _backward(): 
            #formula: dL/da = dL/dout * dout/da
            #where:
            #dL/dout: the gradient flowing from downstream (adjoint), it measures how much the final loss changes with respect to the node's output 
            #dout/da and dout/db: the local gradient, where out measures how much the output of the current node changes if we change the input
            #   d(tanh(x))/da = s(1.702 * x) + 1.702 * s(1.702 * x) * (1 - s(1.702 * x))
            #L represent the loss function (which is compose of many smaller functions bulding the compotuational grapph)
            #out is the output of the current node 
            
            if self.requires_grad: 
                self_grad = out.data + self.data * 1.702 * out.data * (1 -out.data)
                self.grad += self._unbroadcast(out.grad * self_grad, self.shape)

        out._backward = _backward
        
        #keep track of the computational graph
        out.parents.append(self)
        return out

    def softmax(self):
        """
        Generalizes the sigmoid function to multidimensional vectors, converting logit scores into a normalized categorical probabily distribution that sums to 1.0,
        It takes a vector as input and turns it into a probability distribution, where all outputs of the group sums up to 1.0. 
        """
        x = self.data - np.max(self.data, axis=-1, keepdims=True) #normalize the value along each inner row subtracting the max of each row to avoid float overflow
        exp = np.exp(x) 
        result = exp / np.sum(exp, axis=-1, keepdims=True) #sum exponentials per row and divide so each row sums to 1
        out = Tensor(data=result, dtype=self.dtype, requires_grad=self.requires_grad)

        def _backward(): 
            #formula: dL/da = dL/dout * dout/da
            #where:
            #dL/dout: the gradient flowing from downstream (adjoint), it measures how much the final loss changes with respect to the node's output 
            #   dL/dx_j = sum_i (g_i * ds_i/dx_j) = sum_i (g_i * softmax_i * (delta_ij - softmax_j)) = s_j * (g_j - sum_i g_i * s_i)
            #dout/da and dout/db: the local gradient, where out measures how much the output of the current node changes if we change the input
            #   d(softmax(x)_i)/dx_j = softmax_i * (delta_ij - softmax_j), where i is the ith output of the softmax for the ith input vector:
            #   where delta_ij = 1 for i == j and delta_ij = 0 for i != j
            #L represent the loss function (which is compose of many smaller functions bulding the compotuational grapph)
            #out is the output of the current node 
            
            if self.requires_grad: 
                avg = np.sum(out.grad * out.data, axis=-1, keepdims=True)
                grad = out.data * (out.grad - avg)
                self.grad += self._unbroadcast(grad, self.shape)

        out._backward = _backward
        
        #keep track of the computational graph
        out.parents.append(self)
        return out
    
    def _build_graph(self, node: Tensor, graph: list = None, visited: set[Tensor] = None):
        """Perform post-order dfs to topological sort the computational graph"""
        if graph is None:
            graph = []

        if visited is None:
            visited = set()

        if node not in visited:
            visited.add(node)

            for parent in node.parents:
                self._build_graph(parent, graph, visited)
            
            graph.append(node)  #post order traversal 

        return graph

    def backward(self): 
        """
        Traverse the topological sorted computational graph and accumulate gradients starting from the loss Tensor
        """
        graph = self._build_graph(self)
        print(f"Computational graph:\n {graph}")   
        
        #visit each node of the computational graph in reverse topological order and accumulate gradients going backward
        self.grad = np.ones(self.shape) #initialize the gradient of the last node of the computational graph (seeding)
        for node in reversed(graph):
            node._backward()

    def __repr__(self):
        return f"data: {self.data}, shape: {self.shape}, requires_grad: {self.requires_grad}".replace("\n", " ")

    def zero_grad(self):
        self.grad = 0.0
    
    @property
    def T(self):
        result = self.data.T
        return Tensor(result)

    @property
    def nbytes(self):
        """ Return memory usage in bytes"""
        return self.data.nbytes
    

if __name__ == "__main__":
    print(sys.path[0])

    #test broadcasting operations
    x = Tensor([[1, 2, 3],[4,5,6]])
    y = Tensor([1,2,3])
    z = x + 2 * y
    z.backward()
    print(z.grad)
    print(x.grad)
    print(y.grad)

    #reduction operation
    z.zero_grad()
    x.zero_grad()
    y.zero_grad()
    print(z.grad)
    print(x.grad)
    print(y.grad)
    w = x.mean()
    w.backward()
    print(x.grad)

    #matrix multiplication
    x.zero_grad()
    y.zero_grad()
    z.zero_grad()
    z = x @ y
    print(z)
    z.backward()
    print(z)
    print(z.grad)
    print(x.grad)
    print(y.grad)

    #reshape 
    y.reshape(-1,1) #reshape into a column vector 
    print(y.data)
    
    #transpose
    print(x.T.data)

    #nonlinear activation functions
    x.zero_grad()
    s = x.sigmoid()
    s.backward()
    print(s.data)
    print(x.grad)

    r = Tensor([[-1.0, 0, 4], [100, -3.0, -7.1]])
    s = r.relu()
    s.backward()
    print(s.data)
    print(r.grad)

    t = Tensor([0.5, 0.1, 3])
    s = t.tanh()
    s.backward()
    print(s.data)
    print(t.grad)

    t.zero_grad()
    g = t.gelu()
    g.backward()
    print(g.data)
    print(t.grad)

    x.zero_grad()
    s.zero_grad()
    s = x.softmax()
    s.backward()
    print(s.data)
    print(x.grad)