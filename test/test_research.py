import os
import tempfile
import unittest
import pandas as pd
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from entropi.databases.models import Base, Field, Research, Author, Institution, research_authors, research_institutions
from entropi.services.research import create_research_data


class TestResearchService(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine("sqlite:///:memory:")
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine)
        self.session = self.Session()

        # Seed test Field
        self.field = Field(id="field-1", name="Information")
        self.session.add(self.field)
        self.session.commit()

    def tearDown(self):
        self.session.close()

    def test_upload_research_data_success(self):
        data = {
            "title": ["AI IN HEALTHCARE", "QUANTUM COMPUTING"],
            "abstract": ["A STUDY ON AI IN MEDICAL IMAGING.", "AN OVERVIEW OF QUANTUM ALGORITHMS."],
            "year": [2024, "2025.0"],
            "author": [
                "Alice Smith [NIDN: 1001] (First Author); Bob Johnson (Co-Author)",
                "Charlie Brown [NIDN: 1002] (Lead)",
            ],
            "institution": [
                "Universitas Indonesia; ITB",
                "MIT",
            ],
            "field": ["information", "  INFORMATION  "],
            "started at": ["2024-01-15", "2025-02-01"],
            "finished at": ["2024-12-31", "2025-11-30"],
        }
        df = pd.DataFrame(data)

        with tempfile.NamedTemporaryFile(suffix=".xlsx", delete=False) as tmp:
            tmp_path = tmp.name
        
        try:
            df.to_excel(tmp_path, index=False)
            result = create_research_data(tmp_path, self.session)

            self.assertEqual(result.total, 2)
            self.assertEqual(result.skipped, 0)

            # Query database
            researches = self.session.scalars(select(Research)).all()
            self.assertEqual(len(researches), 2)
            self.assertEqual(researches[0].year, 2024)
            self.assertEqual(researches[1].year, 2025)
            self.assertEqual(researches[0].field_id, "field-1")
            self.assertEqual(researches[1].field_id, "field-1")

            authors = self.session.scalars(select(Author)).all()
            self.assertEqual(len(authors), 3)

            institutions = self.session.scalars(select(Institution)).all()
            self.assertEqual(len(institutions), 3)

            # Verify junction tables
            author_links = self.session.execute(select(research_authors)).all()
            self.assertEqual(len(author_links), 3)

            inst_links = self.session.execute(select(research_institutions)).all()
            self.assertEqual(len(inst_links), 3)

        finally:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)

    def test_upload_research_data_with_missing_optional_fields(self):
        data = {
            "title": ["PAPER WITHOUT OPTIONAL FIELDS"],
            "abstract": [None],
            "year": [None],
            "author": [None],
            "institution": [None],
            "field": ["Unknown Field"],
            "started at": [None],
            "finished at": [None],
        }
        df = pd.DataFrame(data)

        with tempfile.NamedTemporaryFile(suffix=".xlsx", delete=False) as tmp:
            tmp_path = tmp.name

        try:
            df.to_excel(tmp_path, index=False)
            result = create_research_data(tmp_path, self.session)

            self.assertEqual(result.total, 1)
            self.assertEqual(result.skipped, 0)

            researches = self.session.scalars(select(Research)).all()
            self.assertEqual(len(researches), 1)
            self.assertIsNone(researches[0].abstract)
            self.assertIsNone(researches[0].field_id)
            self.assertEqual(researches[0].year, 0)
        finally:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)

    def test_upload_research_data_duplicate_skipping(self):
        data = {
            "title": ["DUPLICATE PAPER"],
            "abstract": ["SAME ABSTRACT"],
            "year": [2024],
            "author": ["Dave (Author)"],
            "institution": ["Harvard"],
            "field": ["Information"],
            "started at": ["2024-01-01"],
            "finished at": ["2024-06-01"],
        }
        df = pd.DataFrame(data)

        with tempfile.NamedTemporaryFile(suffix=".xlsx", delete=False) as tmp:
            tmp_path = tmp.name

        try:
            df.to_excel(tmp_path, index=False)

            # First upload
            res1 = create_research_data(tmp_path, self.session)
            self.assertEqual(res1.total, 1)
            self.assertEqual(res1.skipped, 0)

            # Second upload of the same file
            res2 = create_research_data(tmp_path, self.session)
            self.assertEqual(res2.total, 0)
            self.assertEqual(res2.skipped, 1)

        finally:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)


if __name__ == "__main__":
    unittest.main()
