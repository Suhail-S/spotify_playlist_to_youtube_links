"""Step 2: add a YouTube search link to every song in the file written by fetch_playlist.py.

    python add_youtube_links.py                       # playlist_songs.txt -> playlist_songs_with_links.txt
    python add_youtube_links.py my_songs.txt -o my_songs_with_links.txt

No account or API key is needed: each link is a YouTube search for "<song> <artist>".
"""
import argparse
import unicodedata
from pathlib import Path
from urllib.parse import quote_plus

HEADER = "Artist | Song | Album | Year | Link"


def normalize_text(s: str) -> str:
    # Normalize unicode (e.g., curly quotes) and squeeze spaces
    s = unicodedata.normalize("NFKC", s).strip()
    # Common typographic apostrophe -> ASCII
    s = s.replace("’", "'").replace("‘", "'")
    # Collapse internal whitespace
    return " ".join(s.split())


def is_separator(line: str) -> bool:
    # A line made only of dashes (the row under the header)
    stripped = line.strip()
    return bool(stripped) and set(stripped) == {"-"}


def build_link(song: str, artist: str) -> str:
    query = f"{normalize_text(song)} {normalize_text(artist)}"
    return "https://www.youtube.com/results?search_query=" + quote_plus(query)


def add_links(lines: list[str]) -> list[str]:
    """Return the output rows for the given input lines (header, separator, then one row per song)."""
    out_rows = [HEADER, "-" * len(HEADER)]
    first = True
    for line in lines:
        if not line.strip() or is_separator(line):
            continue
        if first:
            first = False
            if "Artist" in line and "Song" in line:
                continue  # the input's own header
        parts = [p.strip() for p in line.split("|")]
        if len(parts) < 4:
            continue  # not a song row
        artist, song, album, year = parts[:4]
        out_rows.append(f"{artist} | {song} | {album} | {year} | {build_link(song, artist)}")
    return out_rows


def main() -> None:
    parser = argparse.ArgumentParser(description="Add a YouTube search link to every song in a playlist file.")
    parser.add_argument("input", nargs="?", default="playlist_songs.txt", help="file from fetch_playlist.py (default: %(default)s)")
    parser.add_argument("-o", "--output", default="playlist_songs_with_links.txt", help="file to write (default: %(default)s)")
    args = parser.parse_args()

    source = Path(args.input)
    if not source.exists():
        raise SystemExit(f"Input file not found: {source}")
    rows = add_links(source.read_text(encoding="utf-8").splitlines())
    Path(args.output).write_text("\n".join(rows) + "\n", encoding="utf-8")
    print(f"Done. Wrote {len(rows) - 2} songs with links to {args.output}")


if __name__ == "__main__":
    main()
