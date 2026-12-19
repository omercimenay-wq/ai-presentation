"""Küçük örneklerle yönlendirme, desen ve ölçüm kontrolleri."""

import unittest

import numpy as np
from threadpoolctl import threadpool_limits

from baselines.centers import class_centers, nearest
from experiments.evaluate import experiment
from experiments.graph import append_node, walk
from experiments.triples import coordinates, cube_scores, forbidden


class RoutingTests(unittest.TestCase):
    def test_centers(self):
        x = np.array([[0.0], [2.0], [8.0], [10.0]])
        centers = class_centers(x, np.array([0, 0, 1, 1]))
        np.testing.assert_allclose(centers, [[1.0], [9.0]])
        np.testing.assert_array_equal(
            nearest(np.array([[5.0], [8.0]]), centers), [0, 1]
        )

    def test_existing_edges_stay_fixed(self):
        def new_node():
            return {
                "net": (None, np.eye(1), np.zeros(1)),
                "lo": np.zeros((1, 1)),
                "hi": np.ones((1, 1)),
                "q": 0.4,
                "edge": np.array([-1, -1]),
            }

        graph = [new_node()]
        append_node(graph, new_node(), np.array([[3.0]]))
        edges = graph[0]["edge"].copy()
        append_node(graph, new_node(), np.array([[4.0]]))
        np.testing.assert_array_equal(graph[0]["edge"], edges)
        dest, visits, _ = walk(np.array([[0.5], [4.0]]), graph)
        np.testing.assert_array_equal(dest, [0, 2])
        np.testing.assert_array_equal(visits, [1, 3])

    def test_three_way_information(self):
        even, odd = np.array([0, 3, 5, 6]), np.array([1, 2, 4, 7])
        for i, j in ((0, 1), (0, 2), (1, 2)):

            def pairs(values, i=i, j=j):
                return np.bincount(
                    2 * ((values >> i) & 1) + ((values >> j) & 1), minlength=4
                )

            np.testing.assert_array_equal(pairs(even), pairs(odd))
        banks = [forbidden(np.tile(v, 4)[:, None]) for v in (even, odd)]
        codes = np.arange(8)
        np.testing.assert_array_equal(
            cube_scores(codes[:, None], banks).argmin(1), np.isin(codes, odd)
        )

    def test_coordinates_in_full_rank_frame(self):
        g = np.random.default_rng(7)
        h, p = g.normal(size=(40, 8)), g.normal(size=(32, 8))
        q = np.linalg.qr(g.normal(size=(8, 8)))[0] @ np.diag(np.linspace(0.5, 2, 8))
        b = g.normal(size=8)
        np.testing.assert_allclose(
            coordinates(h, p), coordinates(h @ q + b, p @ q + b), atol=1e-10
        )

    def test_split_pipeline(self):
        with threadpool_limits(limits=1):
            result = experiment("split", 101)
        self.assertAlmostEqual(result["ilk"] - result["kayip"], result["grafik"])
        self.assertTrue(1 <= result["ziyaret"] <= 5)
        for key in ("grafik", "tam", "iki_yari", "kup", "sinif_piksel", "sinif_iz"):
            self.assertTrue(0 <= result[key + "_rakam"] <= result[key] <= 100)


if __name__ == "__main__":
    unittest.main()
