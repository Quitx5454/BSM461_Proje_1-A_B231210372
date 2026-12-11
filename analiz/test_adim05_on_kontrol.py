"""Servis kurulum ön kontrolünü gerçek ES'e yazmadan sınar."""
import ast
import unittest
from pathlib import Path
from urllib.error import HTTPError

source = Path(__file__).with_name('adim05_servis.py').read_text(encoding='utf-8')
tree = ast.parse(source)
function = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'on_kontrol')
module = ast.fix_missing_locations(ast.Module(body=[function], type_ignores=[]))


class OnKontrolTest(unittest.TestCase):
    def run_case(self, response):
        calls = []
        def http(method, path, data=None):
            calls.append((method, path))
            return response(method, path)
        import urllib.error
        ns = {'http': http, 'urllib': urllib, 'schemas': {'oran': {}, 'yollar': {}}, 'PREFIX': 'z6z9-es01-'}
        exec(compile(module, 'adim05_servis.py', 'exec'), ns)
        return ns['on_kontrol'], calls

    @staticmethod
    def missing():
        raise HTTPError('http://example.invalid', 404, 'missing', {}, None)

    def test_hedef_varsa_yazmadan_durur(self):
        fn, calls = self.run_case(lambda method, path: {'count': 1})
        with self.assertRaisesRegex(RuntimeError, 'Hedef indeks zaten var'):
            fn()
        self.assertTrue(all(method == 'GET' for method, _ in calls))

    def test_ikinci_kaynak_yoksa_yazmadan_durur(self):
        def response(method, path):
            if method == 'GET' or 'yollar' in path:
                self.missing()
            return {'hits': {'total': {'value': 1}, 'hits': [{}]}}
        fn, calls = self.run_case(response)
        with self.assertRaisesRegex(RuntimeError, 'Kaynak indeks bulunamadı'):
            fn()
        self.assertFalse(any(method in ('PUT', 'DELETE') for method, _ in calls))

    def test_iki_dolu_kaynak_kabul_edilir(self):
        def response(method, path):
            if method == 'GET':
                self.missing()
            return {'hits': {'total': {'value': 1}, 'hits': [{}]}}
        fn, calls = self.run_case(response)
        self.assertEqual(set(fn()), {'oran', 'yollar'})
        self.assertEqual(len(calls), 4)

    def test_bos_kaynak_reddedilir(self):
        def response(method, path):
            if method == 'GET':
                self.missing()
            return {'hits': {'total': {'value': 0}, 'hits': []}}
        fn, calls = self.run_case(response)
        with self.assertRaisesRegex(RuntimeError, 'Kaynak boş'):
            fn()
        self.assertFalse(any(method in ('PUT', 'DELETE') for method, _ in calls))

    def test_eksik_kopyalanacak_buyuk_kaynak_reddedilir(self):
        def response(method, path):
            if method == 'GET':
                self.missing()
            return {'hits': {'total': {'value': 1001}, 'hits': [{}]}}
        fn, calls = self.run_case(response)
        with self.assertRaisesRegex(RuntimeError, "1000'den fazla"):
            fn()
        self.assertFalse(any(method in ('PUT', 'DELETE') for method, _ in calls))


if __name__ == '__main__':
    unittest.main()
