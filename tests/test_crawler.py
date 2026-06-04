from pathlib import Path
import tempfile
import unittest

from src.crawler import crawl_to_markdown, extract_tables, tables_to_markdown


class TestCrawler(unittest.TestCase):
    def test_extracts_html_table(self) -> None:
        html = """
        <table>
          <tr><th>Segment</th><th>Risk</th></tr>
          <tr><td>Groups</td><td>High</td></tr>
        </table>
        """
        tables = extract_tables(html)
        markdown = tables_to_markdown(tables, "inline")

        self.assertEqual(tables[0][0], ["Segment", "Risk"])
        self.assertIn("| Groups | High |", markdown)

    def test_crawls_local_file_to_markdown(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            html_path = temp_path / "sample.html"
            output_path = temp_path / "external_context.md"
            html_path.write_text(
                "<table><tr><th>A</th><th>B</th></tr><tr><td>1</td><td>2</td></tr></table>",
                encoding="utf-8",
            )

            crawl_to_markdown(str(html_path), output_path)

            self.assertTrue(output_path.exists())
            self.assertIn("| 1 | 2 |", output_path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()

