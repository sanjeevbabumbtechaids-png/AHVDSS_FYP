import os
import tempfile
import unittest

from config import resolve_inference_backend


class InferenceBackendTests(unittest.TestCase):
    def test_prefers_local_when_model_file_exists(self):
        with tempfile.NamedTemporaryFile(suffix=".pt", delete=False) as handle:
            model_path = handle.name
        try:
            self.assertEqual(resolve_inference_backend(prefer_local=True, model_path=model_path), "local_yolo")
        finally:
            os.remove(model_path)

    def test_falls_back_to_roboflow_when_local_disabled(self):
        self.assertEqual(resolve_inference_backend(prefer_local=False, model_path="missing.pt"), "roboflow")


if __name__ == "__main__":
    unittest.main()
