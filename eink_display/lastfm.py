import requests

from . import config


class NowPlaying:
    def __init__(self, name, artist, now_playing, track_playcount=None):
        self.name = name
        self.artist = artist
        self.now_playing = now_playing
        self.track_playcount = track_playcount

    def key(self):
        return (self.name, self.artist, self.now_playing)


def fetch_now_playing():
    try:
        res = requests.get(config.PROXY_URL, timeout=8)
        res.raise_for_status()
        data = res.json()
        track = data.get("recenttracks", {}).get("track", [None])[0]
        if not track:
            return None
        return NowPlaying(
            name=track.get("name", "Unknown track"),
            artist=(track.get("artist") or {}).get("#text")
                or (track.get("artist") or {}).get("name", "Unknown artist"),
            now_playing=(track.get("@attr") or {}).get("nowplaying") == "true",
        )
    except Exception as err:
        print(f"[lastfm] fetch failed: {err}")
        return None


def fetch_track_playcount(artist, track):
    try:
        res = requests.get(config.PROXY_URL, params={
            "method": "track.getinfo",
            "artist": artist,
            "track": track,
        }, timeout=8)
        res.raise_for_status()
        data = res.json()
        count = (data.get("track") or {}).get("userplaycount")
        return int(count) if count is not None else None
    except Exception as err:
        print(f"[lastfm] track playcount fetch failed: {err}")
        return None


def fetch_total_scrobbles():
    try:
        res = requests.get(config.PROXY_URL, params={
            "method": "user.getinfo",
        }, timeout=8)
        res.raise_for_status()
        data = res.json()
        count = (data.get("user") or {}).get("playcount")
        return int(count) if count is not None else None
    except Exception as err:
        print(f"[lastfm] total scrobbles fetch failed: {err}")
        return None
