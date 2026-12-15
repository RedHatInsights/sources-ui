import importlib.util
from pathlib import Path
import unittest

script_path = Path(__file__).parent / "langfuse-post-run.py"
spec = importlib.util.spec_from_file_location("langfuse_post_run", script_path)
langfuse_post_run = importlib.util.module_from_spec(spec)
spec.loader.exec_module(langfuse_post_run)
derive_scores_url = langfuse_post_run.derive_scores_url


class TestDeriveScoresUrl(unittest.TestCase):
    def test_scores_url_with_path_prefix(self):
        env = {"OTEL_EXPORTER_OTLP_TRACES_ENDPOINT": "https://example.com/prefix/api/public/otel/v1/traces"}
        self.assertEqual(derive_scores_url(env), "https://example.com/prefix/api/public/scores")

    def test_scores_url_with_nested_subpath(self):
        env = {"OTEL_EXPORTER_OTLP_TRACES_ENDPOINT": "https://example.com/nested/subpath/api/public/otel"}
        self.assertEqual(derive_scores_url(env), "https://example.com/nested/subpath/api/public/scores")

    def test_scores_url_without_prefix(self):
        env = {"OTEL_EXPORTER_OTLP_TRACES_ENDPOINT": "https://example.com/api/public/otel/v1/traces"}
        self.assertEqual(derive_scores_url(env), "https://example.com/api/public/scores")

    def test_scores_url_with_custom_path(self):
        env = {"OTEL_EXPORTER_OTLP_TRACES_ENDPOINT": "https://telemetry.example.com/custom/path/api/public/otel"}
        self.assertEqual(derive_scores_url(env), "https://telemetry.example.com/custom/path/api/public/scores")

    def test_scores_url_with_trailing_slash(self):
        env = {"OTEL_EXPORTER_OTLP_TRACES_ENDPOINT": "https://example.com/prefix/api/public/otel/"}
        self.assertEqual(derive_scores_url(env), "https://example.com/prefix/api/public/scores")

    def test_scores_url_with_custom_port(self):
        env = {"OTEL_EXPORTER_OTLP_TRACES_ENDPOINT": "https://example.com:8443/prefix/api/public/otel/v1/traces"}
        self.assertEqual(derive_scores_url(env), "https://example.com:8443/prefix/api/public/scores")

    def test_scores_url_fallback_to_host(self):
        env = {"UIE_FULLSEND_LANGFUSE_HOST": "https://example.com/subpath"}
        self.assertEqual(derive_scores_url(env), "https://example.com/subpath/api/public/scores")

    def test_scores_url_fallback_to_langfuse_host(self):
        env = {"LANGFUSE_HOST": "https://example.com"}
        self.assertEqual(derive_scores_url(env), "https://example.com/api/public/scores")

    def test_scores_url_missing_endpoint_and_host(self):
        with self.assertRaises(ValueError):
            derive_scores_url({})


if __name__ == "__main__":
    unittest.main()
