# Spotify playlist to YouTube links

Two small Python scripts that turn a public Spotify playlist into a text file of its songs, each
with a YouTube search link. Useful for keeping a plain-text copy of a playlist, or for finding the
same songs outside Spotify.

![How it works](docs/images/how-it-works.png)

## What it does

1. **`fetch_playlist.py`** asks the Spotify API for every song in a playlist and writes one line per
   song: `Artist | Song | Album | Year`. It follows the API's pages (100 songs each), so long
   playlists come out complete, and it skips podcast episodes and local files.
2. **`add_youtube_links.py`** reads that file and adds a fifth column: a YouTube search link for
   `<song> <artist>`. It needs no account or API key, because the link is only a search URL. Curly
   apostrophes and other typographic characters are normalised first so the search matches.

The first step writes a file like this:

![Songs file](docs/images/step1-songs.png)

The second step adds the links:

![Links added](docs/images/step2-links.png)

Both files are also in [`examples/`](examples/).

## Install

Needs Python 3.9 or newer.

```sh
git clone https://github.com/Suhail-S/PullSpotfiySongsLinks.git
cd PullSpotfiySongsLinks
python -m venv .venv && source .venv/bin/activate     # optional
pip install -r requirements.txt                       # spotipy, used by step 1 only
```

### Spotify keys (step 1 only)

1. Sign in at <https://developer.spotify.com/dashboard> and create an app (any name; a redirect URI
   such as `http://127.0.0.1:8000/callback` is fine, it is not used).
2. Copy the app's **Client ID** and **Client secret**.
3. `cp .env.example .env` and paste them in:

   ```
   SPOTIPY_CLIENT_ID=your-client-id
   SPOTIPY_CLIENT_SECRET=your-client-secret
   ```

`.env` is ignored by git, so the keys stay on your machine.

## Use

```sh
# 1. Save the playlist's songs
python fetch_playlist.py "https://open.spotify.com/playlist/<playlist id>"

# 2. Add the YouTube links
python add_youtube_links.py
```

That leaves two files in the folder: `playlist_songs.txt` and `playlist_songs_with_links.txt`.

To try step 2 without a Spotify account, run it on the example file:

```sh
python add_youtube_links.py examples/playlist_songs.txt -o with_links.txt
```

### Options

| Script | Option | Meaning |
| --- | --- | --- |
| `fetch_playlist.py` | `playlist` | playlist URL, URI or ID (required) |
| | `-o FILE` | where to write the songs (default `playlist_songs.txt`) |
| | `-q` | do not print the songs, only the summary line |
| `add_youtube_links.py` | `input` | songs file to read (default `playlist_songs.txt`) |
| | `-o FILE` | where to write the result (default `playlist_songs_with_links.txt`) |

## Good to know

- The playlist has to be **public**. The scripts use Spotify's app-only login, which cannot see
  private playlists, and Spotify does not serve some of its own editorial playlists to it.
- The links are **searches**, not specific videos: each opens YouTube's results for that song, and
  the first result is usually the one you want.
- If Spotify rejects the keys or the playlist, `fetch_playlist.py` says so and stops without
  writing a file.

## Layout

```
fetch_playlist.py        step 1: Spotify playlist -> playlist_songs.txt
add_youtube_links.py     step 2: playlist_songs.txt -> playlist_songs_with_links.txt
examples/                a short sample of both files
tests/                   unit tests (no Spotify account or network needed)
docs/images/             images used in this README
.env.example             template for the Spotify keys
requirements.txt
```

## Tests

```sh
python -m unittest discover tests
```
