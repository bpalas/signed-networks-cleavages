# Parity tests

For each method ported from the thesis (`tesis-msc-datascience/experiments/src/tesis`):

1. A fixed set of test graphs (`graphs/`, Arrow, same contract as `shared/schema.md`).
2. Reference outputs produced by the thesis Python code (`reference/<method>.arrow`),
   with the thesis commit hash in the file metadata.
3. A Julia test that runs the port on the same graphs and compares.

Methods to port, in order: spectral axis, PCD, `p_norm`, eigenvector
persistence. The signed maximum-entropy null is new (no thesis reference); it
is validated against the published results of Gallo et al. 2024 instead.
