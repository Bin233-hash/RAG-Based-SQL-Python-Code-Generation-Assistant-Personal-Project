import unittest

from src.config import ProjectPaths
from src.data_loader import ensure_sqlite_database
from src.generator import AnalyticsCodeGenerator
from src.rag import SimpleRAGIndex
from src.validators import validate_python_code, validate_sql


class TestGeneratorValidation(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.paths = ProjectPaths.discover()
        ensure_sqlite_database(cls.paths.data_csv, cls.paths.sqlite_db)
        cls.index = SimpleRAGIndex.from_docs(cls.paths.docs_dir)

    def test_generates_and_validates_cancellation_by_hotel_month(self) -> None:
        generator = AnalyticsCodeGenerator(self.index)
        artifact = generator.generate(
            "Which hotel type has the highest cancellation rate by month?",
            provider="template",
        )

        self.assertIn("SELECT", artifact.sql)
        self.assertIn("analysis", artifact.python_code)
        self.assertEqual(artifact.expected_columns, [
            "hotel",
            "arrival_date_month",
            "booking_count",
            "cancellation_rate",
        ])

        sql_result = validate_sql(artifact.sql, self.paths.sqlite_db, artifact.expected_columns)
        python_result = validate_python_code(
            artifact.python_code,
            self.paths.data_csv,
            artifact.expected_columns,
        )

        self.assertTrue(sql_result.passed, sql_result.errors)
        self.assertTrue(python_result.passed, python_result.errors)
        self.assertGreater(len(sql_result.preview), 0)
        self.assertGreater(len(python_result.preview), 0)

    def test_blocks_destructive_sql(self) -> None:
        result = validate_sql("DROP TABLE hotel_bookings", self.paths.sqlite_db)
        self.assertFalse(result.passed)


if __name__ == "__main__":
    unittest.main()

