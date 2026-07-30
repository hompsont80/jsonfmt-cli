import json
import tempfile
import unittest
from pathlib import Path

import jsonfmt


class RenderJsonTest(unittest.TestCase):
    def test_sort_keys_orders_nested_objects(self):
        value = {'b': {'z': 1, 'a': 2}, 'a': [3, 2]}
        text = jsonfmt.render_json(value, jsonfmt.FormatOptions(indent=2, sort_keys=True))
        self.assertLess(text.index('a'), text.index('b'))
        self.assertEqual(json.loads(text), value)

    def test_zero_indent_keeps_valid_json(self):
        text = jsonfmt.render_json({'a': 1}, jsonfmt.FormatOptions(indent=0))
        self.assertEqual(json.loads(text), {'a': 1})


class ProcessFileTest(unittest.TestCase):
    def test_in_place_writes_backup_and_sorted_text(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'config.json'
            path.write_text('{"b": 1, "a": 2}', encoding='utf-8')
            options = jsonfmt.FormatOptions(sort_keys=True, in_place=True)
            result = jsonfmt.process_file(path, options)
            self.assertTrue(result.changed)
            self.assertEqual(result.backup, Path(str(path) + '.bak'))
            self.assertTrue(result.backup.exists())
            content = path.read_text(encoding='utf-8')
            self.assertEqual(json.loads(content), {'a': 2, 'b': 1})
            self.assertLess(content.index('a'), content.index('b'))

    def test_check_mode_reports_without_writing(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'config.json'
            original = '{"b": 1, "a": 2}'
            path.write_text(original, encoding='utf-8')
            code = jsonfmt.main([str(path), '--sort', '--check'])
            self.assertEqual(code, 1)
            self.assertEqual(path.read_text(encoding='utf-8'), original)
            self.assertFalse(Path(str(path) + '.bak').exists())

    def test_invalid_indent_returns_two(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'config.json'
            path.write_text('{}', encoding='utf-8')
            self.assertEqual(jsonfmt.main([str(path), '--indent', '9']), 2)

    def test_missing_file_returns_one(self):
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / 'missing.json'
            self.assertEqual(jsonfmt.main([str(missing)]), 1)


if __name__ == '__main__':
    unittest.main()
