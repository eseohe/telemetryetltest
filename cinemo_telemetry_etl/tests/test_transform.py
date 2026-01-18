import unittest
import pandas as pd
from datetime import datetime
from src.etl.transform import clean_and_flatten_data, aggregate_by_region_and_type, get_top_active_cars

class TestTransform(unittest.TestCase):

    def setUp(self):
        # Sample raw logs for testing
        self.sample_logs = [
            {
                "timestamp": "2026-01-01T10:00:00",
                "car_id": "CAR_001",
                "event_type": "media_play",
                "region": "Europe",
                "metadata": {"duration_sec": 120, "app_name": "Spotify"}
            },
            {
                "timestamp": "2026-01-01T10:05:00",
                "car_id": "CAR_002",
                "event_type": "voice_command",
                "region": "North America",
                "metadata": {"command_intent": "play_music"}
            },
            {
                "timestamp": "2026-01-01T10:10:00",
                "car_id": "CAR_001",
                "event_type": "media_play",
                "region": "Europe",
                "metadata": {"duration_sec": 180, "app_name": "Spotify"}
            },
            {
                "timestamp": "2026-01-01T10:15:00",
                "car_id": None, # Missing car_id
                "event_type": "system_error",
                "region": "Asia",
                "metadata": {"error_code": 500}
            },
            {
                "timestamp": "2026-01-01T10:20:00",
                "car_id": "CAR_003",
                "event_type": "app_open",
                "region": "Europe",
                "metadata": {"app_name": "Netflix"}
            },
            {
                "timestamp": "2026-01-01T10:00:00", # Duplicate
                "car_id": "CAR_001",
                "event_type": "media_play",
                "region": "Europe",
                "metadata": {"duration_sec": 120, "app_name": "Spotify"}
            }
        ]

    def test_clean_and_flatten_data_drop_missing(self):
        df = clean_and_flatten_data(self.sample_logs, drop_missing_car_id=True)
        self.assertIsInstance(df, pd.DataFrame)
        self.assertNotIn(None, df["car_id"].unique())
        self.assertFalse(df.duplicated().any())
        self.assertIn("duration_sec", df.columns)
        self.assertIn("app_name", df.columns)
        self.assertEqual(len(df), 4) # 1 missing car_id + 1 duplicate dropped

    def test_clean_and_flatten_data_flag_missing(self):
        df = clean_and_flatten_data(self.sample_logs, drop_missing_car_id=False)
        self.assertIsInstance(df, pd.DataFrame)
        self.assertIn("UNKNOWN", df["car_id"].unique())
        self.assertFalse(df.duplicated().any())
        self.assertEqual(len(df), 5) # 1 duplicate dropped

    def test_aggregate_by_region_and_type(self):
        df = clean_and_flatten_data(self.sample_logs, drop_missing_car_id=False)
        aggregated_df = aggregate_by_region_and_type(df)
        self.assertIsInstance(aggregated_df, pd.DataFrame)
        self.assertIn("region", aggregated_df.columns)
        self.assertIn("event_type", aggregated_df.columns)
        self.assertIn("event_count", aggregated_df.columns)
        
        # Expected counts (after dropping duplicate and flagging missing car_id)
        # Europe, media_play: 2
        # North America, voice_command: 1
        # Asia, system_error: 1 (car_id UNKNOWN)
        # Europe, app_open: 1
        self.assertEqual(aggregated_df[(aggregated_df["region"] == "Europe") & (aggregated_df["event_type"] == "media_play")]["event_count"].iloc[0], 2)
        self.assertEqual(aggregated_df["event_count"].sum(), 5)

    def test_get_top_active_cars(self):
        df = clean_and_flatten_data(self.sample_logs, drop_missing_car_id=False)
        top_cars_df = get_top_active_cars(df, top_n=2)
        self.assertIsInstance(top_cars_df, pd.DataFrame)
        self.assertIn("car_id", top_cars_df.columns)
        self.assertIn("event_count", top_cars_df.columns)
        self.assertEqual(len(top_cars_df), 2)
        self.assertEqual(top_cars_df.iloc[0]["car_id"], "CAR_001")
        self.assertEqual(top_cars_df.iloc[0]["event_count"], 2)

if __name__ == '__main__':
    unittest.main()
