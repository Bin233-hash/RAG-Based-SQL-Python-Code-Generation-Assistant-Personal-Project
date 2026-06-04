from pathlib import Path
import unittest

from src.config import ProjectPaths
from src.rag import SimpleRAGIndex


class TestSimpleRAGIndex(unittest.TestCase):
    def test_retrieves_schema_and_business_rules(self) -> None:
        paths = ProjectPaths.discover()
        index = SimpleRAGIndex.from_docs(paths.docs_dir)

        results = index.retrieve("cancellation rate hotel_bookings is_canceled SQL", top_k=3)

        self.assertGreaterEqual(len(results), 1)
        combined = "\n".join(result.text for result in results)
        self.assertIn("is_canceled", combined)
        self.assertTrue(any(Path(result.source).suffix == ".md" for result in results))


if __name__ == "__main__":
    unittest.main()

