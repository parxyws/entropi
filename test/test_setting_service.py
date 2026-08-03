import unittest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from entropi.databases.models import Base, MLConfig
from entropi.services.setting import (
    DEFAULT_SETTINGS,
    get_all_settings,
    get_setting,
    get_settings_dict,
    update_settings_batch,
    upsert_setting,
)


class TestSettingService(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine("sqlite:///:memory:")
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine)
        self.session = self.Session()

    def tearDown(self):
        self.session.close()

    def test_get_settings_dict_default(self):
        settings = get_settings_dict(self.session)
        self.assertEqual(settings["confidence_threshold"], 0.20)
        self.assertEqual(settings["gap_threshold"], 0.03)

    def test_upsert_and_get_setting(self):
        config = upsert_setting(self.session, key="confidence_threshold", value=0.25, description="Updated")
        self.assertEqual(config.value, 0.25)
        self.assertEqual(config.description, "Updated")

        val = get_setting(self.session, key="confidence_threshold")
        self.assertEqual(val, 0.25)

    def test_update_settings_batch(self):
        batch = {"confidence_threshold": 0.30, "gap_threshold": 0.05, "custom_threshold": 0.80}
        updated = update_settings_batch(self.session, batch)

        self.assertEqual(updated["confidence_threshold"], 0.30)
        self.assertEqual(updated["custom_threshold"], 0.80)

        all_settings = get_all_settings(self.session)
        self.assertEqual(len(all_settings), 3)


if __name__ == "__main__":
    unittest.main()
