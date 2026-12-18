"""Client contract tests using local fakes only; no service calls or update checks."""
import base64
import binascii
import contextlib
import importlib.util
import io
import json
import tempfile
import unittest
import urllib.error
import urllib.request
from pathlib import Path
from unittest import mock


MODULE_PATH = Path(__file__).resolve().parents[1] / "scripts" / "processon_api_client.py"
SPEC = importlib.util.spec_from_file_location("processon_api_client", MODULE_PATH)
CLIENT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CLIENT)


class FakeResponse:
    status = 200
    headers = {"Content-Type": "application/json"}

    def __init__(self, payload=b"{}"):
        self.payload = payload

    def read(self):
        return self.payload

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False


class FakeStreamResponse(FakeResponse):
    def __iter__(self):
        for value in ("创建图结果：", "flowchart LR\nA-->B", "[DONE]"):
            yield ("data: " + json.dumps({"a": value}, ensure_ascii=False) + "\n").encode("utf-8")
            yield b"\n"


class ProcessOnClientTest(unittest.TestCase):
    def test_bearer_header_is_normalized(self):
        headers = CLIENT.build_headers("secret")
        self.assertEqual("Bearer secret", headers["Authorization"])
        self.assertNotIn("secret", json.dumps(CLIENT.build_stream_payload("prompt")))

    def test_unapproved_origin_is_rejected_before_opening(self):
        def opener(*_args, **_kwargs):
            self.fail("must not send credentials to an unapproved origin")

        with self.assertRaises(ValueError):
            CLIENT.open_json_request(
                "https://smart.processon.com.evil.invalid/v1/api", CLIENT.build_headers("secret"),
                {}, opener=opener,
            )

    def test_explicit_custom_origin_is_supported(self):
        calls = []

        def opener(request, timeout):
            calls.append(request.full_url)
            return FakeResponse()

        CLIENT.open_json_request(
            "https://example.invalid/v1/api", {}, {}, opener=opener,
            allowed_api_origins=("https://example.invalid",), max_retries=0,
        )
        self.assertEqual(["https://example.invalid/v1/api"], calls)

    def test_explicit_transient_retries_are_bounded(self):
        attempts = []
        sleeps = []

        def opener(_request, timeout):
            attempts.append(timeout)
            if len(attempts) < 3:
                raise urllib.error.URLError("temporary")
            return FakeResponse()

        response = CLIENT.open_json_request(
            "https://example.invalid", {}, {"prompt": "x"}, timeout=7,
            opener=opener, sleeper=sleeps.append,
            allowed_api_origins=("https://example.invalid",), max_retries=2,
        )
        self.assertIsInstance(response, FakeResponse)
        self.assertEqual([7, 7, 7], attempts)
        self.assertEqual([1, 2], sleeps)

    def test_zero_retries_does_not_repeat_post(self):
        calls = []

        def opener(_request, timeout):
            calls.append(timeout)
            raise urllib.error.URLError("delivery outcome unknown")

        with self.assertRaises(urllib.error.URLError):
            CLIENT.open_json_request(
                "https://example.invalid", {}, {}, opener=opener,
                allowed_api_origins=("https://example.invalid",), max_retries=0,
                sleeper=lambda _delay: self.fail("must not sleep"),
            )
        self.assertEqual(1, len(calls))

    def test_authentication_error_is_not_retried(self):
        attempts = []

        def opener(request, timeout):
            attempts.append(timeout)
            raise urllib.error.HTTPError(request.full_url, 401, "unauthorized", {}, io.BytesIO())

        with self.assertRaises(urllib.error.HTTPError) as caught:
            CLIENT.open_json_request(
                "https://example.invalid", {}, {}, opener=opener,
                allowed_api_origins=("https://example.invalid",), max_retries=2,
                sleeper=lambda _delay: self.fail("must not sleep for 401"),
            )
        caught.exception.close()
        self.assertEqual(1, len(attempts))

    def test_redirect_is_blocked(self):
        request = urllib.request.Request("https://smart.processon.com/v1/api")
        with self.assertRaises(urllib.error.HTTPError) as caught:
            CLIENT.NoRedirectHandler().redirect_request(
                request, io.BytesIO(), 302, "redirect", {}, "https://example.invalid",
            )
        caught.exception.close()

    def test_rendered_image_uses_output_directory_without_overwriting(self):
        image_bytes = b"image-data-fixture"
        payload = {"content": [{"type": "image", "mimeType": "image/png", "data": base64.b64encode(image_bytes).decode()}]}
        with tempfile.TemporaryDirectory() as temp_dir, mock.patch.object(CLIENT, "datetime") as clock:
            clock.now.return_value.strftime.return_value = "fixed-time"
            first = CLIENT.build_final_image_payload(payload, "test", output_dir=temp_dir)
            second = CLIENT.build_final_image_payload(payload, "test", output_dir=temp_dir)
            first_path = Path(first["data"]["primarySavedImagePath"])
            second_path = Path(second["data"]["primarySavedImagePath"])
            self.assertEqual(Path(temp_dir), first_path.parent)
            self.assertNotEqual(first_path, second_path)
            self.assertEqual(image_bytes, first_path.read_bytes())
            self.assertEqual(image_bytes, second_path.read_bytes())

    def test_invalid_image_data_is_not_saved(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            with self.assertRaises(binascii.Error):
                CLIENT.save_image_content("test", [{"type": "image", "mimeType": "image/png", "data": "%%%"}], temp_dir)
            self.assertEqual([], list(Path(temp_dir).glob("*.png")))

    def test_error_description_does_not_include_body_or_url(self):
        error = urllib.error.HTTPError(
            "https://example.invalid/private", 401, "private-reason", {}, io.BytesIO(b"secret-body"),
        )
        message = CLIENT.describe_error(error)
        error.close()
        self.assertIn("401", message)
        self.assertNotIn("private", message)
        self.assertNotIn("secret", message)

    def test_render_failure_preserves_dsl_and_returns_nonzero(self):
        error = urllib.error.HTTPError(
            "https://smart.processon.com/v1/api/generate/img", 500, "private-reason", {}, io.BytesIO(b"secret-body"),
        )
        output = io.StringIO()
        with mock.patch.dict(CLIENT.os.environ, {"PROCESSON_API_KEY": "test-secret"}), \
                mock.patch.object(CLIENT, "DSL_STREAM_API_URL", "https://smart.processon.com/v1/chat/completion"), \
                mock.patch.object(CLIENT, "IMAGE_RENDER_API_URL", "https://smart.processon.com/v1/api/generate/img"), \
                mock.patch.object(CLIENT, "open_json_request", side_effect=[FakeStreamResponse(), error]), \
                contextlib.redirect_stdout(output):
            with self.assertRaises(SystemExit) as caught:
                CLIENT.generate_diagram("fixture", output_mode="text")
        self.assertEqual(2, caught.exception.code)
        self.assertIn("flowchart LR", output.getvalue())
        self.assertNotIn("test-secret", output.getvalue())
        self.assertNotIn("secret-body", output.getvalue())


if __name__ == "__main__":
    unittest.main()