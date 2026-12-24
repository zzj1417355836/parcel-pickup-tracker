import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from parcel_pickup_sms import parse_pickup_sms


class ParseTest(unittest.TestCase):
    def test_cainiao_style(self):
        r = parse_pickup_sms("【菜鸟驿站】您的韵达包裹已到站，凭 27-4-3001 到幸福小区菜鸟驿站1号店取件。")
        self.assertEqual(r["code"], "27-4-3001")
        self.assertIn("1号店", r["station"])
        self.assertEqual(r["carrier"], "韵达")

    def test_unrelated_sms_ignored(self):
        self.assertIsNone(parse_pickup_sms("您的验证码是 123456，请勿泄露。"))

    def test_no_code_ignored(self):
        self.assertIsNone(parse_pickup_sms("您的包裹正在派送中，请保持电话畅通。"))


if __name__ == "__main__":
    unittest.main()
