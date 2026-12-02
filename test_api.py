from pathlib import Path
import tempfile
import unittest

from enfusion_api import search


class ApiTests(unittest.TestCase):
    def test_missing_installation_is_not_a_successful_search(self):
        self.assertFalse(search(None, 'SCR_PlayerController')['available'])

    def test_html_lookup_omits_script_contents(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)/'classSCR__PlayerController.html'
            path.write_text('<h1>SCR_PlayerController</h1><p>GetControlledEntity</p><script>hidden_function</script>')
            result = search(Path(temp), 'SCR_PlayerController')
            self.assertEqual(len(result['matches']), 1)
            self.assertNotIn('hidden_function', result['matches'][0]['excerpt'])

    def test_bound_is_reported_instead_of_claiming_complete_search(self):
        with tempfile.TemporaryDirectory() as temp:
            for index in range(3):
                (Path(temp)/f'{index}.html').write_text('<p>unrelated</p>')
            result = search(Path(temp), 'missing class', max_reads=1)
            self.assertTrue(result['truncated_scan'])
            self.assertEqual(result['files_read'], 1)

    def test_invalid_queries_rejected(self):
        for query in ('', 'x', 12):
            with self.subTest(query=query), self.assertRaises(ValueError):
                search(None, query)


if __name__ == '__main__':
    unittest.main()
