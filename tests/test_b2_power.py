from math import comb

import pytest

from scripts.b2_power import joint_power


def test_exact_joint_tail():
    # At n=10, P(X>=9)=11/1024 > .01 and P(X>=10)=1/1024.
    critical, power = joint_power(10, 0.01, 0.05)
    assert critical == 10
    assert power == pytest.approx(0.55**20)


def test_discrete_cutoff_and_power():
    n = 60
    k, power = joint_power(n, 0.01, 0.05)
    null = sum(comb(n, i) for i in range(k, n + 1)) / 2**n
    assert null <= 0.01 < null + comb(n, k - 1) / 2**n
    assert power < joint_power(2000, 0.01, 0.05)[1]
