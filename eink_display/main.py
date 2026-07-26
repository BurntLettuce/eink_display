import signal
import sys
import time

from . import config
from .display import EinkPanel, draw_frame
from .lastfm import fetch_now_playing, fetch_track_playcount, fetch_total_scrobbles
from .touch import TouchInput

_running = True


def _handle_shutdown(signum, frame):
    global _running
    _running = False


def main():
    signal.signal(signal.SIGTERM, _handle_shutdown)
    signal.signal(signal.SIGINT, _handle_shutdown)

    panel = EinkPanel()
    panel.init()

    try:
        touch = TouchInput()
    except Exception as err:
        print(f"[touch] unavailable, continuing without it: {err}")
        touch = None

    last_key = object()
    last_poll = 0.0
    poll_count = 0
    total_scrobbles = None
    now_playing = None

    print("[main] started")

    while _running:
        now = time.monotonic()

        if touch is not None and touch.poll():
            print("[touch] tap -> new face")
            frame = draw_frame(now_playing, total_scrobbles=total_scrobbles)
            panel.partial_refresh(frame)

        if now - last_poll >= config.POLL_INTERVAL_SECONDS:
            last_poll = now
            poll_count += 1

            now_playing = fetch_now_playing()
            key = now_playing.key() if now_playing else None

            if poll_count % config.SCROBBLE_TOTAL_REFRESH_EVERY_N_POLLS == 1:
                fetched_total = fetch_total_scrobbles()
                if fetched_total is not None:
                    total_scrobbles = fetched_total

            if key != last_key:
                last_key = key
                if now_playing is not None:
                    now_playing.track_playcount = fetch_track_playcount(
                        now_playing.artist, now_playing.name
                    )
                frame = draw_frame(now_playing, total_scrobbles=total_scrobbles)
                panel.partial_refresh(frame)
                print(f"[main] redrew: {key}")

        time.sleep(0.3)

    print("[main] shutting down")
    panel.sleep()
    sys.exit(0)


if __name__ == "__main__":
    main()
