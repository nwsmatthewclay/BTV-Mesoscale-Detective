import unittest
import numpy as np

from kinematics import calculate_kinematics


class KinematicDiagnosticsTests(unittest.TestCase):
    def setUp(self):
        self.height = np.arange(500.0, 6501.0, 500.0)
        terrain = 325.0
        self.profile = {
            "pressure_hpa": 950.0 - self.height * 0.08,
            "u_ms": 4.0 + 0.002 * self.height,
            "v_ms": 1.0 + 0.001 * self.height,
            "geopotential_m2_s2": (terrain + self.height) * 9.80665,
            "surface_pressure_hpa": np.full(len(self.height), 980.0),
            "surface_geopotential_m2_s2": np.full(len(self.height), terrain * 9.80665),
            "u10_ms": np.full(len(self.height), 4.02),
            "v10_ms": np.full(len(self.height), 1.01),
        }

    def test_terrain_relative_shear_uses_geopotential_and_10m_anchor(self):
        result = calculate_kinematics(self.profile)
        expected_u = 0.002 * (1000.0 - 10.0)
        expected_v = 0.001 * (1000.0 - 10.0)
        self.assertAlmostEqual(result["shear_0_1km_u_ms"], expected_u, places=6)
        self.assertAlmostEqual(result["shear_0_1km_v_ms"], expected_v, places=6)
        self.assertAlmostEqual(
            result["shear_0_1km_kt"],
            np.hypot(expected_u, expected_v) * 1.9438444924406,
            places=6,
        )
        self.assertAlmostEqual(result["kinematic_terrain_height_m_msl"], 325.0)

    def test_bunkers_motion_and_srh_are_finite(self):
        result = calculate_kinematics(self.profile)
        for name in (
            "bunkers_right_u_ms", "bunkers_right_v_ms",
            "bunkers_left_u_ms", "bunkers_left_v_ms",
            "srh_1km_right_positive_m2s2", "srh_1km_right_negative_m2s2", "srh_1km_right_m2s2",
            "srh_1km_left_positive_m2s2", "srh_1km_left_negative_m2s2", "srh_1km_left_m2s2",
            "srh_3km_right_positive_m2s2", "srh_3km_right_negative_m2s2", "srh_3km_right_m2s2",
            "srh_3km_left_positive_m2s2", "srh_3km_left_negative_m2s2", "srh_3km_left_m2s2",
        ):
            self.assertTrue(np.isfinite(result[name]), name)
        self.assertNotEqual(result["bunkers_right_u_ms"], result["bunkers_left_u_ms"])
        for mover in ("right", "left"):
            for depth in (1, 3):
                positive = result[f"srh_{depth}km_{mover}_positive_m2s2"]
                negative = result[f"srh_{depth}km_{mover}_negative_m2s2"]
                total = result[f"srh_{depth}km_{mover}_m2s2"]
                self.assertGreaterEqual(positive, 0.0)
                self.assertLessEqual(negative, 0.0)
                self.assertAlmostEqual(total, positive + negative, places=8)

    def test_srh_matches_metpy_sign_convention(self):
        result = calculate_kinematics(self.profile)
        storm_u = result["bunkers_right_u_ms"]
        storm_v = result["bunkers_right_v_ms"]
        # The 0-1 km layer uses the 10-m anchor and the 500-m and 1-km levels.
        u = np.array([4.02, 4.0 + 0.002 * 500.0, 4.0 + 0.002 * 1000.0])
        v = np.array([1.01, 1.0 + 0.001 * 500.0, 1.0 + 0.001 * 1000.0])
        ur = u - storm_u
        vr = v - storm_v
        expected = np.sum(ur[1:] * vr[:-1] - ur[:-1] * vr[1:])
        self.assertAlmostEqual(result["srh_1km_right_m2s2"], expected, places=6)

    def test_below_ground_pressure_levels_are_excluded(self):
        profile = {key: np.asarray(value).copy() for key, value in self.profile.items()}
        profile["pressure_hpa"][0] = 1005.0
        result = calculate_kinematics(profile)
        self.assertTrue(np.isfinite(result["shear_0_1km_kt"]))

    def test_insufficient_profile_depth_is_rejected(self):
        profile = {key: np.asarray(value).copy() for key, value in self.profile.items()}
        mask = np.arange(len(self.height)) < 5
        profile = {key: value[mask] for key, value in profile.items()}
        with self.assertRaises(ValueError):
            calculate_kinematics(profile)


if __name__ == "__main__":
    unittest.main()
