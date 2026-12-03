"""Carte vivante : le Maroc est un seul territoire continu, Sahara occidental inclus."""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from views import map_page  # noqa: E402


class MoroccoMapTest(unittest.TestCase):
    def setUp(self):
        self.rows = map_page._rows("Équilibré")
        self.morocco = next(r for r in self.rows if r["country"]["id"] == "morocco")

    def test_geometry_is_one_closed_outline_down_to_the_south(self):
        features = map_page.MOROCCO_GEOJSON["features"]
        self.assertEqual(len(features), 1)
        geometry = features[0]["geometry"]
        self.assertEqual(geometry["type"], "Polygon")  # pas de MultiPolygon
        self.assertEqual(len(geometry["coordinates"]), 1)  # ni trou ni coupure
        ring = geometry["coordinates"][0]
        self.assertEqual(ring[0], ring[-1])
        lats = [lat for _, lat in ring]
        self.assertLess(min(lats), 21.0)
        self.assertGreater(max(lats), 35.5)

    def test_figure_draws_morocco_once_from_its_own_geometry(self):
        fig = map_page._map_figure(self.rows, "Attractivité", "Équilibré", selected_id="morocco")
        drawn = [code for trace in fig.data for code in trace.locations]
        self.assertEqual(sorted(drawn), sorted(r["country"]["iso3"] for r in self.rows))
        trace = next(t for t in fig.data if "MAR" in t.locations)
        self.assertEqual(list(trace.locations), ["MAR"])
        self.assertEqual(trace.locationmode, "geojson-id")
        self.assertEqual(sum(bool(t.showscale) for t in fig.data), 1)

    def test_point_index_fallback_follows_the_traces(self):
        for curve, series in enumerate(map_page._map_series(self.rows)):
            for index, row in enumerate(series):
                event = {"selection": {"points": [{"curve_number": curve, "point_index": index}]}}
                self.assertEqual(map_page._selected_country_id(event, self.rows), row["country"]["id"])


if __name__ == "__main__":
    unittest.main()
