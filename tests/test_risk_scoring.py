import unittest

from risk_scoring import calculate_composite_risk


SECTOR_WEIGHTS = {
    "AI": {
        "technical_risk": 0.35,
        "capital_intensity": 0.15,
        "regulatory_exposure": 0.30,
        "hardware_dependency": 0.10,
    },
    "Space Tech": {
        "technical_risk": 0.35,
        "capital_intensity": 0.35,
        "regulatory_exposure": 0.20,
        "hardware_dependency": 0.30,
    },
    "Robotics & Automation": {
        "technical_risk": 0.30,
        "capital_intensity": 0.25,
        "regulatory_exposure": 0.25,
        "hardware_dependency": 0.30,
    },
    "Advanced Materials": {
        "technical_risk": 0.25,
        "capital_intensity": 0.40,
        "regulatory_exposure": 0.30,
        "hardware_dependency": 0.25,
    },
}


def scores(value):
    return {
        dimension: {"score": value}
        for dimension in (
            "technical_risk",
            "capital_intensity",
            "regulatory_exposure",
            "hardware_dependency",
        )
    }


class CompositeRiskTests(unittest.TestCase):
    def test_all_sectors_keep_maximum_score_at_five(self):
        for sector, weights in SECTOR_WEIGHTS.items():
            with self.subTest(sector=sector):
                self.assertAlmostEqual(calculate_composite_risk(scores(5), weights), 5.0)

    def test_all_sectors_keep_minimum_score_at_one(self):
        for sector, weights in SECTOR_WEIGHTS.items():
            with self.subTest(sector=sector):
                self.assertAlmostEqual(calculate_composite_risk(scores(1), weights), 1.0)

    def test_normalized_result_matches_weighted_average(self):
        weights = {"technical_risk": 2, "capital_intensity": 1}
        risk_scores = {
            "technical_risk": {"score": 5},
            "capital_intensity": {"score": 1},
        }
        self.assertAlmostEqual(
            calculate_composite_risk(risk_scores, weights),
            (5 * 2 + 1 * 1) / 3,
        )

    def test_result_is_invariant_to_uniform_weight_scaling(self):
        risk_scores = {
            "technical_risk": {"score": 4},
            "capital_intensity": {"score": 2},
        }
        original = calculate_composite_risk(
            risk_scores, {"technical_risk": 0.3, "capital_intensity": 0.7}
        )
        scaled = calculate_composite_risk(
            risk_scores, {"technical_risk": 3, "capital_intensity": 7}
        )
        self.assertAlmostEqual(original, scaled)

    def test_missing_or_invalid_score_uses_neutral_default(self):
        result = calculate_composite_risk(
            {"technical_risk": {"score": "not-a-number"}},
            {"technical_risk": 1},
        )
        self.assertEqual(result, 3.0)

    def test_scores_are_clamped_to_documented_range(self):
        result = calculate_composite_risk(
            {"technical_risk": {"score": 9}},
            {"technical_risk": 1},
        )
        self.assertEqual(result, 5.0)

    def test_rejects_zero_or_negative_total_weights(self):
        with self.assertRaises(ValueError):
            calculate_composite_risk({}, {"technical_risk": 0})

    def test_rejects_negative_weight(self):
        with self.assertRaises(ValueError):
            calculate_composite_risk({}, {"technical_risk": -0.1})


if __name__ == "__main__":
    unittest.main()
