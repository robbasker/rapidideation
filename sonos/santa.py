#!/usr/bin/env python3
"""
Jingle Santa's sleigh bells on the Kitchen Sonos at 11pm (US Eastern) on Christmas Eve.

GitHub can't start a run at exactly 11pm by itself, so this gets started a bit early
(by the Vestaboard workflow, which the outside timer runs at 10:30pm and 10:47pm),
waits until 11pm on the dot, then plays. At any other time it does nothing.

    python3 santa.py          what GitHub runs
    python3 sonos.py santa    play the bells right now, to try them out
"""

import time
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import sonos

TIME_ZONE = ZoneInfo("America/New_York")
MONTH, DAY, HOUR = 12, 24, 23   # Christmas Eve, 11pm
START_WAITING = timedelta(minutes=45)  # a run that starts earlier than this before 11pm does nothing
TRIES = 3


def seconds_to_wait(now):
    """Seconds until the bells, or None if this run isn't in the 45 minutes before them.

    A run that starts after 11pm gets None too. That matters: Vestaboard runs queue up
    one behind another, so the 10:47pm run only starts once the 10:30pm one has played
    the bells, and it mustn't play them again.
    """
    bells = datetime(now.astimezone(TIME_ZONE).year, MONTH, DAY, HOUR, tzinfo=TIME_ZONE)
    wait = bells - now
    return wait.total_seconds() if timedelta(0) < wait <= START_WAITING else None


def main():
    wait = seconds_to_wait(datetime.now(timezone.utc))
    if wait is None:
        print("It's not just before 11pm on Christmas Eve, so no sleigh bells.")
        return
    print(f"Santa is on his way. Waiting {wait / 60:.0f} minutes, until 11pm...", flush=True)
    time.sleep(wait)
    for attempt in range(1, TRIES + 1):
        try:
            sonos.play_sound("santa")
            return
        except (SystemExit, OSError) as problem:
            print(f"Try {attempt} of {TRIES} didn't work: {problem}", flush=True)
            if attempt == TRIES:
                raise
            time.sleep(5)


if __name__ == "__main__":
    main()
