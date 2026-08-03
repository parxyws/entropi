import logging
import os
import tempfile
import unittest
from pathlib import Path

from app.core.logger import get_logger, setup_logging


class TestLogger(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.log_path = Path(self.tmp_dir.name)

    def tearDown(self):
        self.tmp_dir.cleanup()

    def test_setup_logging_creates_files(self):
        app_logger = setup_logging(log_dir=self.log_path, log_level="DEBUG")
        
        self.assertTrue(self.log_path.exists())

        test_msg = "Test logging output line"
        app_logger.info(test_msg)

        error_logger = get_logger("app.error_test")
        error_msg = "Test error logging output line"
        error_logger.error(error_msg)

        # Flush handlers
        for handler in logging.getLogger().handlers:
            handler.flush()

        app_log_file = self.log_path / "app.log"
        error_log_file = self.log_path / "error.log"

        self.assertTrue(app_log_file.exists())
        self.assertTrue(error_log_file.exists())

        with open(app_log_file, "r", encoding="utf-8") as f:
            app_content = f.read()
            self.assertIn(test_msg, app_content)

        with open(error_log_file, "r", encoding="utf-8") as f:
            error_content = f.read()
            self.assertIn(error_msg, error_content)


if __name__ == "__main__":
    unittest.main()
