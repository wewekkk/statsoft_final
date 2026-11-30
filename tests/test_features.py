import unittest

from features import extract


class FeatureTest(unittest.TestCase):
    def test_fifty_character_text(self):
        text = "晨光越過屋簷照在桌上，巷口小店緩緩打開木門——我把熱茶倒進白瓷杯裡。遠處傳來早班車的聲音，薄荷葉上留著昨夜雨水。"
        sizes, features, status = extract(text)
        self.assertEqual(sizes, [10, 10, 10, 10, 10])
        self.assertEqual(status, "ok")
        expected = dict(mean_section_length=10, mean_sentence_length=25,
                        section_ratio_5=1, section_sd=0, section_iqr=0, section_skew=0,
                        burstiness=0, punct_comma_per100=4,
                        punct_period_per100=4, punct_dash_per100=2)
        self.assertEqual({key: features[key] for key in expected}, expected)

    def test_boundaries(self):
        self.assertEqual(extract(""), ([], {}, "沒有可計數的文字或數字"))
        sizes, features, status = extract("文字" * 200)
        self.assertEqual(sizes, [400])
        self.assertEqual(features["burstiness"], 0)
        self.assertEqual(status, "無切分標點，全文視為一小節")
        self.assertEqual(extract("ABC123, version 2.5!")[0], [6, 9])
