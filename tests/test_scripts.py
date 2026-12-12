"""Run with: python -m unittest discover tests"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import add_youtube_links
import fetch_playlist


def track(name, artists, album="Album", date="2021-09-03", **extra):
    return {"track": {"name": name, "artists": [{"name": a} for a in artists],
                      "album": {"name": album, "release_date": date}, "type": "track", "is_local": False, **extra}}


class FakeSpotify:
    """Two pages of results, like the real API for a playlist of more than 100 songs."""

    def __init__(self, pages):
        self.pages = pages

    def playlist_items(self, playlist, **kwargs):
        return {"items": self.pages[0], "next": "page-1" if len(self.pages) > 1 else None}

    def next(self, results):
        i = int(results["next"].split("-")[1])
        return {"items": self.pages[i], "next": f"page-{i + 1}" if i + 1 < len(self.pages) else None}


class FetchTests(unittest.TestCase):
    def test_follows_pages_and_skips_non_songs(self):
        pages = [
            [track("Papi’s Home", ["Drake"]), {"track": None}, track("Local", ["Me"], is_local=True)],
            [track("Fair Trade", ["Drake", "Travis Scott"]), track("Episode", ["Host"], type="episode"),
             track("No Date", ["X"], date="")],
        ]
        tracks = fetch_playlist.fetch_all_tracks(FakeSpotify(pages), "playlist")
        self.assertEqual(tracks, [("Drake", "Papi’s Home", "Album", "2021"),
                                  ("Drake, Travis Scott", "Fair Trade", "Album", "2021"),
                                  ("X", "No Date", "Album", "")])

    def test_format(self):
        lines = fetch_playlist.format_lines([("Drake", "TSU", "Certified Lover Boy", "2021")])
        self.assertEqual(lines, ["Artist | Song | Album | Year", "-" * 28, "Drake | TSU | Certified Lover Boy | 2021"])


class LinkTests(unittest.TestCase):
    def test_link_uses_plain_apostrophe_and_encodes(self):
        self.assertEqual(add_youtube_links.build_link("Papi’s Home", "Drake"),
                         "https://www.youtube.com/results?search_query=Papi%27s+Home+Drake")

    def test_rows(self):
        rows = add_youtube_links.add_links(["Artist | Song | Album | Year", "-----", "",
                                            "Drake | TSU | Certified Lover Boy | 2021", "not a song row"])
        self.assertEqual(rows[0], "Artist | Song | Album | Year | Link")
        self.assertEqual(rows[2:], ["Drake | TSU | Certified Lover Boy | 2021 | "
                                    "https://www.youtube.com/results?search_query=TSU+Drake"])

    def test_file_without_header_keeps_first_song(self):
        rows = add_youtube_links.add_links(["Drake | TSU | Certified Lover Boy | 2021"])
        self.assertEqual(len(rows), 3)


if __name__ == "__main__":
    unittest.main()
