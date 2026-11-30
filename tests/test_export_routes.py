import unittest
from unittest.mock import patch

import app as screenify_app


class ExportRoutesTests(unittest.TestCase):
    def setUp(self):
        self.client = screenify_app.app.test_client()
        with self.client.session_transaction() as session:
            session["id_hrd"] = 1
            session["nama_hrd"] = "Test HRD"

    def test_export_session_returns_csv(self):
        with (
            patch.object(screenify_app, "ambil_info_sesi", return_value=("Staff IT", [])),
            patch.object(screenify_app, "ambil_semua_pelamar", return_value=[{"nama": "Kandidat Test"}]),
            patch.object(screenify_app, "_perbarui_data_export_dari_cv"),
        ):
            response = self.client.get("/export/46")

        self.assertEqual(response.status_code, 200)
        self.assertIn("text/csv", response.content_type)
        self.assertIn("Kandidat Test", response.get_data(as_text=True))

    def test_export_lolos_returns_csv(self):
        with (
            patch.object(
                screenify_app,
                "ambil_semua_pelamar_lolos",
                return_value=[{"nama": "Kandidat Lolos", "id_lowongan": 46}],
            ),
            patch.object(screenify_app, "_perbarui_data_export_dari_cv"),
        ):
            response = self.client.get("/export-lolos")

        self.assertEqual(response.status_code, 200)
        self.assertIn("text/csv", response.content_type)
        self.assertIn("Kandidat Lolos", response.get_data(as_text=True))


if __name__ == "__main__":
    unittest.main()
