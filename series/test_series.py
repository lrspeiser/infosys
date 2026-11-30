"""Run with python3 -m unittest series.test_series (Mac dependencies not needed)."""
import unittest
from tools import series_video as s


class SeriesTests(unittest.TestCase):
    def test_catalog_and_art(self):
        s.validate()

    def test_alignment(self):
        a={"characters":list("A test"),"character_start_times_seconds":[0,.1,.2,.3,.4,.5],
           "character_end_times_seconds":[.1,.2,.3,.4,.5,.6]}
        self.assertEqual(s.words(a),[("A",0,.1),("test",.2,.6)])

    def test_drafts(self):
        for row in s.catalog(True):
            timeline=s.draft_timeline(s.episode(row["slug"]))
            self.assertEqual(len(timeline),6)
            self.assertEqual(timeline[0]["t0"],0)
            self.assertLess(timeline[-1]["end"],60)
            self.assertTrue(all(a["end"]<=b["t0"] for a,b in zip(timeline,timeline[1:])))


if __name__=="__main__":
    unittest.main()
