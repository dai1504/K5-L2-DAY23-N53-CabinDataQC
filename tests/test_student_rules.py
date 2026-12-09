"""Boundary examples for the consent rule used in the AI prompt record."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import kiem_cabin as qc


class ConsentRuleExamples(unittest.TestCase):
    def test_five_invalid_and_five_valid_cases(self):
        tick = {key: "1" for key in ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi")}
        valid = {**tick, "person_id": "P001", "nguoi_tick": "nguoi_tham_gia", "trang_thai": "hieu_luc"}
        forms = {
            "C_OK": valid,
            "C_OTHER": {**valid, "person_id": "P002"},
            "C_UNTICK": {**valid, "lien_he": "0"},
            "C_WITHDRAWN": {**valid, "trang_thai": "da_rut"},
        }
        rows = [
            ("bad_missing", "real", ""),
            ("bad_unknown", "real", "C_NO"),
            ("bad_person", "real", "C_OTHER"),
            ("bad_tick", "real", "C_UNTICK"),
            ("bad_withdrawn", "real", "C_WITHDRAWN"),
            ("ok_real_1", "real", "C_OK"),
            ("ok_real_2", "real", "C_OK"),
            ("ok_real_3", "real", "C_OK"),
            ("ok_synth_1", "synth", ""),
            ("ok_synth_2", "synth", ""),
        ]
        batch = {"manifest": [dict(file=name, person_id="P001", source=source, consent_id=cid)
                              for name, source, cid in rows], "phieu": forms}
        with patch.object(qc, "FLAGS", []):
            qc.todo1_hoso_phieu(batch)
            self.assertEqual({row["doi_tuong"] for row in qc.FLAGS},
                             {"bad_missing", "bad_unknown", "bad_person", "bad_tick", "bad_withdrawn"})
            self.assertEqual(len(qc.FLAGS), 5)


if __name__ == "__main__":
    unittest.main()
