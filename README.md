# Machine Learning Problems

I am studying data science with a focus on mathematics and statistics. This repository is a record of the machine learning problems I work through as I learn the mathematics and implementation of each algorithm.

My aim is to understand what is happening mathematically, implement it myself and be able to apply the same idea to an unfamiliar problem. I mainly use Python, NumPy and PyTorch. I refer to documentation and use hints when I get stuck, especially when learning a new topic.

## Selected implementations

<!-- selected:start -->
**[Whitening Transform](whitening_transform/)**

Sample covariance, eigendecomposition and variance rescaling, including rank deficient data.

**[Hessian Matrix and Convexity of Linear Regression Loss](hessian_matrix_and_convexity/)**

Second order loss curvature and positive semidefiniteness using the Hessian spectrum.

**[Softmax Numerical Stability and Log Sum Exp](softmax_numerical_stability/)**

Direct and stable softmax calculations in the presence of floating point overflow or underflow.

**[Product Chain Gradient Checking](product_chain_gradient_checking/)**

Analytical derivatives and forward difference estimates for a scalar computation graph.

**[Norm Gated Linear Transform](norm_gated_linear_transform/)**

Matrix multiplication followed by Euclidean norm based row selection.
<!-- selected:end -->

## Implementations

<!-- catalogue:start -->
**25 implementations**

1. [Aggregation Functions](aggregation_functions/)
2. [Basic Indexing](basic_indexing/)
3. [Boolean Masking](boolean_masking/)
4. [Column Scaling](column_scaling/)
5. [Fancy Indexing](fancy_indexing/)
6. [Filter and Extract](filter_and_extract/)
7. [Hadamard Product](hadamard_product/)
8. [Hessian Matrix and Convexity of Linear Regression Loss](hessian_matrix_and_convexity/)
9. [Min Max Normalization](min_max_normalization/)
10. [Mutation Trap](mutation_trap/)
11. [Norm Gated Linear Transform](norm_gated_linear_transform/)
12. [Normalize Columns](normalize_columns/)
13. [Outer Sum](outer_sum/)
14. [Pairwise Differences](pairwise_differences/)
15. [Product Chain Gradient Checking](product_chain_gradient_checking/)
16. [Reshaping Arrays](reshaping_arrays/)
17. [Row Extremes](row_extremes/)
18. [Row Scaling](row_scaling/)
19. [Softmax Numerical Stability and Log Sum Exp](softmax_numerical_stability/)
20. [Sort and Argsort](sort_and_argsort/)
21. [Tensor Operations](tensor_operations/)
22. [Tensor Shape Manipulation](tensor_shape_manipulation/)
23. [Tile and Diff](tile_and_diff/)
24. [Whitening Transform](whitening_transform/)
25. [Z Score Standardization](z_score_standardization/)
<!-- catalogue:end -->

Every problem has its own directory. Each directory contains my submitted implementation and a reference to the original problem. The solutions range from numerical programming exercises to more advanced mathematical and machine learning concepts.

## Usage

Clone this repository and install the dependencies needed for the implementation you want to explore.

```bash
git clone https://github.com/DevAman9/machine_learning_problems.git
cd machine_learning_problems
python -m pip install numpy torch
```

Most implementations are individual functions rather than standalone applications. Open the relevant directory and inspect the function signature before passing in your own data.

## Source and licence

My practice submissions originate on [TensorTonic](https://www.tensortonic.com/). This repository keeps a separate copy of my submitted code and updates the implementation index automatically. The [original submission repository](https://github.com/DevAman9/TensorTonic-Solutions) remains unchanged.

My own implementation code and original documentation are available under the [MIT licence](LICENSE). TensorTonic's problem statements, official solutions, branding and other third party material are not covered by this licence.

Amansingh Bhatia
