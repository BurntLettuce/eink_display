import time

from . import config


class TouchInput:
    def __init__(self):
        from TP_lib import gt1151
        self._gt = gt1151.GT1151()
        self._dev = gt1151.GT_Development()
        self._old = gt1151.GT_Development()
        self._gt.GT_Init()
        self._last_event_time = 0

    def poll(self):
        self._dev.Touch = 1
        self._gt.GT_Scan(self._dev, self._old)
        if not self._dev.TouchpointFlag:
            return False

        self._dev.TouchpointFlag = 0
        now = time.monotonic()
        if now - self._last_event_time < config.TOUCH_DEBOUNCE_SECONDS:
            return False
        self._last_event_time = now
        return True
