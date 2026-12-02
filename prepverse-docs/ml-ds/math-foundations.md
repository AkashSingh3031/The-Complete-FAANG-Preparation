---
id: math-foundations
title: "Math Foundations for ML"
description: "The linear algebra, calculus and gradient descent ideas behind machine learning, with NumPy examples you can run."
---

You do not need advanced mathematics to start, but three ideas explain most of machine learning: **vectors and matrices**, **derivatives**, and **optimisation**.

## Vectors and matrices

A data set with `n` rows and `d` features is a matrix `X` of shape `(n, d)`. A model's weights are a vector `w` of length `d`.

```python title=linear_algebra.py
import numpy as np

X = np.array([[1.0, 2.0], [3.0, 4.0], [5.0, 6.0]])   # 3 samples, 2 features
w = np.array([0.5, -1.0])
b = 2.0

pred = X @ w + b          # matrix-vector product: one prediction per row
print(pred)               # [0.5 0.5 0.5]  (each row: 0.5*x1 - 1.0*x2 + 2.0)
```

| Concept | Meaning in ML |
|---|---|
| Dot product | Weighted sum of features; similarity between vectors |
| Matrix multiplication | Applying a linear layer to a batch of samples |
| Transpose | Swapping rows and columns (`X.T`) |
| Norm | Size of a vector; used in regularisation (L1, L2) |
| Eigenvectors | Directions of variance (used in PCA) |

## Derivatives and gradients

The **derivative** tells how a function changes when its input changes. For many inputs the **gradient** is the vector of partial derivatives and points in the direction of steepest increase.

For squared error `L(w) = (w*x - y)^2` the gradient with respect to `w` is `2 * x * (w*x - y)`.

## Gradient descent

To minimise a loss, repeatedly step against the gradient.

```python title=gradient_descent.py
import numpy as np

# fit y = w * x
x = np.array([1.0, 2.0, 3.0, 4.0])
y = np.array([3.0, 6.0, 9.0, 12.0])    # true w = 3

w, lr = 0.0, 0.01
for step in range(200):
    pred = w * x
    grad = (2 * x * (pred - y)).mean()  # d(MSE)/dw
    w -= lr * grad

print(round(w, 3))                      # about 3.0
```

| Hyper-parameter | Effect |
|---|---|
| Learning rate too small | Slow convergence |
| Learning rate too large | Oscillation or divergence |
| Batch size | Noise vs speed (mini-batch SGD is the default) |

## Why it matters

Training a neural network is the same loop on millions of parameters: compute the loss, compute gradients with backpropagation, update weights. See [Unsupervised learning and neural networks](/docs/ml-ds/unsupervised-and-neural-networks).
