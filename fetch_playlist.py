"""Step 1: save every song of a public Spotify playlist to a text file.

    python fetch_playlist.py "https://open.spotify.com/playlist/<id>"
    python fetch_playlist.py <playlist url or id> -o my_songs.txt

Needs a free Spotify app (https://developer.spotify.com/dashboard). Put its keys in the
environment or in a .env file next to this script:

    SPOTIPY_CLIENT_ID=...
    SPOTIPY_CLIENT_SECRET=...
"""
import argparse
import os
from pathlib import Path

HEADER = "Artist | Song | Album | Year"
FIELDS = "items(track(name,artists(name),album(name,release_date),is_local,type)),next,total"


def load_env(path: Path = Path(__file__).with_name(".env")) -> None:
    """Read KEY=VALUE lines from .env into the environment (existing variables win)."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip("\"'"))


def make_client():
    import spotipy
    from spotipy.oauth2 import SpotifyClientCredentials

    client_id = os.environ.get("SPOTIPY_CLIENT_ID")
    client_secret = os.environ.get("SPOTIPY_CLIENT_SECRET")
    if not client_id or not client_secret:
        raise SystemExit("Set SPOTIPY_CLIENT_ID and SPOTIPY_CLIENT_SECRET (see .env.example).")
    return spotipy.Spotify(auth_manager=SpotifyClientCredentials(client_id=client_id, client_secret=client_secret))


def fetch_all_tracks(sp, playlist: str):
    """
    Fetch ALL tracks from a public playlist, handling pagination (100 per page).
    Skips local files and podcast episodes.
    Returns list of (artist(s), title, album, year).
    """
    items = []
    results = sp.playlist_items(
        playlist,
        limit=100,
        offset=0,
        additional_types=("track",),  # ignore episodes
        fields=FIELDS,
    )
    while True:
        for item in results.get("items", []):
            track = item.get("track")
            if not track:
                continue
            if track.get("type") != "track":
                continue
            if track.get("is_local"):
                continue

            title = track.get("name") or ""
            artists = ", ".join(a.get("name", "") for a in (track.get("artists") or []))
            album = (track.get("album") or {}).get("name", "")
            release_date = (track.get("album") or {}).get("release_date", "")
            year = release_date[:4] if release_date else ""
            items.append((artists, title, album, year))

        if not results.get("next"):
            break
        results = sp.next(results)  # follow the 'next' page URL
    return items


def format_lines(tracks) -> list[str]:
    lines = [HEADER, "-" * len(HEADER)]
    lines += [f"{artist} | {title} | {album} | {year}" for artist, title, album, year in tracks]
    return lines


def main() -> None:
    parser = argparse.ArgumentParser(description="Save the songs of a public Spotify playlist to a text file.")
    parser.add_argument("playlist", help="playlist URL, URI or ID")
    parser.add_argument("-o", "--output", default="playlist_songs.txt", help="file to write (default: %(default)s)")
    parser.add_argument("-q", "--quiet", action="store_true", help="do not print the songs, only the summary")
    args = parser.parse_args()

    load_env()
    import spotipy

    try:
        tracks = fetch_all_tracks(make_client(), args.playlist)
    except (spotipy.SpotifyException, spotipy.oauth2.SpotifyOauthError) as error:
        raise SystemExit(f"Spotify refused the request: {error}\nCheck the keys in .env and that the playlist is public.")
    lines = format_lines(tracks)
    if not args.quiet:
        print("\n".join(lines))
    Path(args.output).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\nSaved {len(tracks)} songs to {args.output}")


if __name__ == "__main__":
    main()
