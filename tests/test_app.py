import http.cookiejar
import unittest
import urllib.parse
import urllib.request
import urllib.error

from app.service import DEMO_PASSWORD, MockHoursService


BASE = "http://127.0.0.1:8000"


class DemoTests(unittest.TestCase):
    def setUp(self):
        self.client = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))

    def read(self, path, data=None):
        encoded = urllib.parse.urlencode(data).encode() if data is not None else None
        with self.client.open(BASE + path, data=encoded) as response:
            return response.status, response.read().decode("utf-8")

    def test_health_and_login(self):
        self.assertIn('"status":"ok"', self.read("/health")[1])
        status, html = self.read("/")
        self.assertEqual(status, 200)
        for name in ("Carmel Cumbuco", "Carmel Charme", "Carmel Taíba", "Carmel Wind"):
            self.assertIn(name, html)

    def test_profiles_filters_and_refresh(self):
        service = MockHoursService()
        for profile in service.profiles():
            self.read("/sair", {})
            status, html = self.read("/entrar", {"username": profile["username"], "password": DEMO_PASSWORD})
            self.assertEqual(status, 200)
            self.assertIn(profile["name"], html)
            self.assertIn(service.dashboard(profile["id"])["balance_label"], html)
            self.assertIn(service.dashboard(profile["id"])["positive_short"], html)
            self.assertIn(service.dashboard(profile["id"])["negative_short"], html)
            for period in ("30", "90", "all"):
                status, fragment = self.read(f"/painel/conteudo?periodo={period}")
                self.assertEqual(status, 200)
                self.assertIn("hours-chart", fragment)
                self.assertIn("Histórico de movimentações", fragment)
            status, fragment = self.read("/painel/sincronizar", {"periodo": "30"})
            self.assertEqual(status, 200)
            self.assertIn("atualizada com sucesso", fragment)

    def test_invalid_credentials_do_not_open_dashboard(self):
        with self.assertRaises(urllib.error.HTTPError) as error:
            self.read("/entrar", {"username": "ana.beatriz", "password": "incorreta"})
        self.assertEqual(error.exception.code, 401)
        self.assertIn("Usuário ou senha demonstrativa inválidos", error.exception.read().decode("utf-8"))
        self.assertIn("Seu usuário", self.read("/")[1])

    def test_minute_consistency(self):
        service = MockHoursService()
        balances = {person["id"]: service.dashboard(person["id"])["balance"] for person in service.profiles()}
        self.assertGreater(balances["ana"], 0)
        self.assertLess(balances["bruno"], 0)
        self.assertEqual(balances["clara"], 0)
        self.assertGreater(balances["diego"], 0)
        for person in service.profiles():
            all_data = service.dashboard(person["id"])
            self.assertEqual(all_data["chart_values"][-1], round(all_data["balance"] / 60, 2))
            self.assertEqual(all_data["period_net_label"], all_data["balance_label"])


if __name__ == "__main__":
    unittest.main()
