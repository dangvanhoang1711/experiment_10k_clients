import unittest

from scripts.build_10k_plan import build_plan, validate


class PlanTest(unittest.TestCase):
    def test_locked_matrix_and_dependencies(self):
        rows = build_plan()
        validate(rows)
        for model in ("dagsnet", "bert", "cnn-bigru-attention", "mlp", "tabm", "sae"):
            self.assertEqual({r["seed"] for r in rows if r["kind"] == "centralized" and r["model"] == model},
                             {41,42,43})
        self.assertEqual({row["model"] for row in rows if row["kind"] == "centralized"},
                         {"dagsnet", "bert", "cnn-bigru-attention", "mlp", "tabm", "sae"})
        can = [row for row in rows if row.get("method") == "canperfl"]
        self.assertEqual(len(can), 18)
        self.assertTrue(all(row["depends_on"] ==
                            [f"{row['model']}-10k-fl-fedavg-s{row['seed']}"] for row in can))


if __name__ == "__main__":
    unittest.main()
