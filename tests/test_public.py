import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location(
    "check_public", Path(__file__).resolve().parents[1] / "scripts" / "check-public.py"
)
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)

class PublicCheckTests(unittest.TestCase):
    def test_forbidden(self):
        for path in ["private/hosts.yml", "a/.env.dev", "a/k3s.yaml",
                     "a/id_ed25519", "a/server.key", "a/config.private.yml",
                     "a/prod.tfstate.backup", "secrets/values.yml"]:
            with self.subTest(path=path):
                self.assertTrue(check.forbidden_path(path))

    def test_allowed(self):
        for path in ["README.md", ".env.example", "kubernetes/clusters/example/namespace.yaml"]:
            with self.subTest(path=path):
                self.assertFalse(check.forbidden_path(path))

    def test_secret_kind(self):
        self.assertIsNotNone(check.SECRET_KIND.search("apiVersion: v1\nkind: Secret\n"))
        self.assertIsNotNone(check.SECRET_KIND.search("kind: 'Secret' # test\n"))
        self.assertIsNone(check.SECRET_KIND.search("kind: SecretStore\n"))
        self.assertIsNone(check.SECRET_KIND.search("# kind: Secret\n"))

if __name__ == "__main__":
    unittest.main()
