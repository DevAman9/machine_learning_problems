# Machine Learning Problems

<!-- badges:start -->
[![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![NumPy](https://img.shields.io/badge/NumPy-013243?style=flat-square&logo=numpy&logoColor=white)](https://numpy.org/)
[![PyTorch](https://img.shields.io/badge/PyTorch-EE4C2C?style=flat-square&logo=pytorch&logoColor=white)](https://pytorch.org/)
[![Licence: MIT](https://img.shields.io/badge/License-MIT-555555?style=flat-square)](LICENSE)
[![Implementations](https://img.shields.io/badge/implementations-26-555555?style=flat-square)](#implementations)
[![Sync implementations](https://github.com/DevAman9/machine_learning_problems/actions/workflows/sync.yml/badge.svg?branch=main)](https://github.com/DevAman9/machine_learning_problems/actions/workflows/sync.yml)
<!-- badges:end -->

My implementations of machine learning problems in Python, using NumPy and PyTorch. I study data science with a focus on mathematics and statistics, and use these problems to work through the maths and implement it in code. I refer to documentation and hints when I get stuck.

[Verified TensorTonic profile](https://www.tensortonic.com/profile/aman_bhatia9327)

[Selected implementations](#selected-implementations) · [All implementations](#implementations) · [Usage](#usage)

## Selected implementations

<!-- selected:start -->
| Implementation | Concepts |
| :--- | :--- |
| [Jacobian of a Neural Network Layer](jacobian_neural_network_layer/) | Analytical Jacobian of a sigmoid layer and numerical verification using central differences. |
| [Whitening Transform](whitening_transform/) | Sample covariance, eigendecomposition and variance rescaling, including rank deficient data. |
| [Hessian Matrix and Convexity of Linear Regression Loss](hessian_matrix_and_convexity/) | Second order loss curvature and positive semidefiniteness using the Hessian spectrum. |
| [Softmax Numerical Stability and Log Sum Exp](softmax_numerical_stability/) | Direct and stable softmax calculations in the presence of floating point overflow or underflow. |
| [Product Chain Gradient Checking](product_chain_gradient_checking/) | Analytical derivatives and forward difference estimates for a scalar computation graph. |
| [Norm Gated Linear Transform](norm_gated_linear_transform/) | Matrix multiplication followed by Euclidean norm based row selection. |
<!-- selected:end -->

## Implementations

<!-- catalogue:start -->
### Neural networks and differentiation

* [Jacobian of a Neural Network Layer](jacobian_neural_network_layer/)
* [Product Chain Gradient Checking](product_chain_gradient_checking/)

### Linear algebra

* [Hadamard Product](hadamard_product/)
* [Norm Gated Linear Transform](norm_gated_linear_transform/)
* [Whitening Transform](whitening_transform/)

### Calculus and optimisation

* [Hessian Matrix and Convexity of Linear Regression Loss](hessian_matrix_and_convexity/)

### Numerical methods and preprocessing

* [Min Max Normalization](min_max_normalization/)
* [Normalize Columns](normalize_columns/)
* [Softmax Numerical Stability and Log Sum Exp](softmax_numerical_stability/)
* [Z Score Standardization](z_score_standardization/)

### Array and tensor programming

* [Aggregation Functions](aggregation_functions/)
* [Basic Indexing](basic_indexing/)
* [Boolean Masking](boolean_masking/)
* [Column Scaling](column_scaling/)
* [Fancy Indexing](fancy_indexing/)
* [Filter and Extract](filter_and_extract/)
* [Mutation Trap](mutation_trap/)
* [Outer Sum](outer_sum/)
* [Pairwise Differences](pairwise_differences/)
* [Reshaping Arrays](reshaping_arrays/)
* [Row Extremes](row_extremes/)
* [Row Scaling](row_scaling/)
* [Sort and Argsort](sort_and_argsort/)
* [Tensor Operations](tensor_operations/)
* [Tensor Shape Manipulation](tensor_shape_manipulation/)
* [Tile and Diff](tile_and_diff/)
<!-- catalogue:end -->

Each problem has its own directory at the root of the repository, with the submitted code and a link to the original exercise. The index is updated automatically when submissions are synced.

## Usage

```bash
git clone https://github.com/DevAman9/machine_learning_problems.git
cd machine_learning_problems
python -m pip install numpy torch
```

The implementations are mostly individual functions. Open the directory of interest and check the function signature for the expected inputs and outputs.

## Source and licence

Problems are from [TensorTonic](https://www.tensortonic.com/). Submitted code is mirrored from my [original submission repository](https://github.com/DevAman9/TensorTonic-Solutions).

My implementation code and original documentation are available under the [MIT licence](LICENSE). TensorTonic's problem statements, official solutions, branding and other third party material are not covered by this licence.

Amansingh Bhatia
