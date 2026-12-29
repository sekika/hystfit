import math
import unittest

import numpy as np

from hystfit import Fit


P = (math.cos(math.radians(75)), 0.24)


def make_model(name, residual):
    f = Fit()
    if name == 'VG':
        f.set_vg(0.4, residual, 0.02, 1.6)
    else:
        f.set_fx(0.4, residual, 45, 1.25, 7.23)
    return f


class RegressionTests(unittest.TestCase):
    def test_main_drying_boundary(self):
        for name in ('VG', 'FX'):
            for residual in (0, 0.05):
                for maximum in (1, 0.9):
                    with self.subTest(model=name, residual=residual, max_se=maximum):
                        f = make_model(name, residual)
                        f.max_se = maximum
                        saturation = np.array([0.8, 0.7, 0.6])
                        theta = residual + saturation * (0.4 - residual)
                        np.testing.assert_allclose(f.h(P, theta, cont=False),
                                                   f.dry_h(saturation), rtol=1e-12)

    def test_drying_from_saturation(self):
        f = make_model('VG', 0)
        np.testing.assert_allclose(f.h(P, [0.4, 0.35, 0.3], cont=False),
                                   [0, 29.406897697603846, 54.67141023137758])

    def test_observed_point_and_restart(self):
        for name, head in (('VG', 200), ('FX', 50)):
            with self.subTest(model=name):
                f = make_model(name, 0.05)
                f.cos_g0 = f.contact(head, 0.2)
                np.testing.assert_allclose(f.h(P, [0.2], cont=False), [head], rtol=1e-12)
                x = [0.2, 0.21, 0.22, 0.21]
                whole = f.h(P, x, cont=False)
                first = f.h(P, x[:3])
                rest = f.h(P, x[2:])
                np.testing.assert_allclose(first + rest[1:], whole, rtol=1e-11)
                np.testing.assert_allclose(rest[0], first[-1], rtol=1e-12)

    def test_near_boundary_scan(self):
        for name in ('VG', 'FX'):
            f = make_model(name, 0.05)
            f.cos_g0 = 0.999999
            theta = [0.35, 0.349999999]
            head = f.h(P, theta, cont=False)
            boundary = f.dry_h((np.asarray(theta) - 0.05) / 0.35)
            self.assertTrue(np.all(np.asarray(head) < boundary))
            self.assertGreater(head[1], head[0])


if __name__ == '__main__':
    unittest.main()
