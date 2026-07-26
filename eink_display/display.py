import math
from PIL import Image, ImageDraw, ImageFont

from . import config

WHITE = 255
BLACK = 0


def _load_font(candidates, size):
    for path, index in candidates:
        try:
            if index is not None:
                return ImageFont.truetype(path, size, index=index)
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


_MONO = [("/usr/share/fonts/truetype/freefont/FreeMono.ttf", None)]
_MONO_BOLD = [("/usr/share/fonts/truetype/freefont/FreeMonoBold.ttf", None)]

_CJK = [
    ("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", 0),
    ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", None),
]

FONT_FACE = _load_font(_MONO_BOLD, 24)
FONT_STAT = _load_font(_MONO, 10)
FONT_STAT_LABEL = _load_font(_MONO, 14)
FONT_STAT_VALUE = _load_font(_MONO_BOLD, 17)
FONT_TITLE_MONO = _load_font(_MONO, 15)
FONT_TITLE_CJK = _load_font(_CJK, 15)
FONT_ARTIST_MONO = _load_font(_MONO, 12)
FONT_ARTIST_CJK = _load_font(_CJK, 12)


def _has_cjk(text):
    for ch in text:
        cp = ord(ch)
        if (0x3040 <= cp <= 0x30FF
                or 0x3400 <= cp <= 0x4DBF
                or 0x4E00 <= cp <= 0x9FFF
                or 0xF900 <= cp <= 0xFAFF
                or 0xAC00 <= cp <= 0xD7A3):
            return True
    return False


def _title_font(text):
    return FONT_TITLE_CJK if _has_cjk(text) else FONT_TITLE_MONO


def _artist_font(text):
    return FONT_ARTIST_CJK if _has_cjk(text) else FONT_ARTIST_MONO


import random

FACES_PLAYING = [
    "(◕‿‿◕)",
    "( ◕‿◕)",
    "(◕‿◕ )",
    "(•‿‿•)",
    "(^‿‿^)",
    "(☼‿‿☼)",
    "(✜‿‿✜)",
    "(⌐■_■)",
    "(♥‿‿♥)",
]
FACES_IDLE = [
    "( ⚆_⚆)",
    "(☉_☉ )",
    "(≖__≖)",
    "(╥☁╥ )",
    "(°▃▃°)",
]
FACES_NONE = [
    "(⇀‿‿↼)",
    "(≖‿‿≖)",
]


def _random_face(playing):
    if playing is None:
        return random.choice(FACES_NONE)
    return random.choice(FACES_PLAYING if playing else FACES_IDLE)


def _draw_face(draw, xy, text, font, fill, mouth_pull=7):
    x, y = xy
    prev = None
    for ch in text:
        advance = font.getlength(ch)
        if prev == "\u203f" and ch == "\u203f":
            x -= mouth_pull
        draw.text((x, y), ch, font=font, fill=fill)
        x += advance
        prev = ch
    return x


def _face_width(text, font, mouth_pull=7):
    width = 0
    prev = None
    for ch in text:
        if prev == "\u203f" and ch == "\u203f":
            width -= mouth_pull
        width += font.getlength(ch)
        prev = ch
    return width


def _truncate(text, font, max_width, draw):
    if draw.textlength(text, font=font) <= max_width:
        return text
    ellipsis = "..."
    while text and draw.textlength(text + ellipsis, font=font) > max_width:
        text = text[:-1]
    return text + ellipsis


def _draw_blossom(draw, cx, cy, r=2.5):
    for i in range(5):
        angle = math.radians(90 + i * 72)
        px = cx + math.cos(angle) * r
        py = cy + math.sin(angle) * r
        draw.ellipse([px - r * 0.7, py - r * 0.7, px + r * 0.7, py + r * 0.7], outline=BLACK)


def _draw_three_quarter_dot(draw, cx, cy, r):
    draw.pieslice([cx - r, cy - r, cx + r, cy + r], start=-90, end=180, fill=BLACK)


def _draw_card_frame(draw):
    w, h = config.DISPLAY_WIDTH, config.DISPLAY_HEIGHT
    draw.rounded_rectangle([3, 3, w - 4, h - 4], radius=12, outline=BLACK, width=2)

    for dx, dy, r in [(0, 0, 3), (-10, 6, 2.3), (-5, 14, 2)]:
        _draw_blossom(draw, w - 16 + dx, 16 + dy, r)
    for dx, dy, r in [(0, 0, 3), (-10, -6, 2.3), (-5, -14, 2)]:
        _draw_blossom(draw, w - 16 + dx, h - 16 + dy, r)


def draw_frame(now_playing, total_scrobbles=None):
    img = Image.new("1", (config.DISPLAY_WIDTH, config.DISPLAY_HEIGHT), WHITE)
    draw = ImageDraw.Draw(img)

    _draw_card_frame(draw)

    text_x = 16
    stats_x = 152
    text_width = stats_x - text_x - 8

    if now_playing is None:
        _draw_face(draw, (text_x, 46), _random_face(None), FONT_FACE, BLACK)
        draw.text((text_x, 76), "nothing to show", font=FONT_ARTIST_MONO, fill=BLACK)
        return img

    title_font = _title_font(now_playing.name)
    title = _truncate(now_playing.name, title_font, text_width, draw)
    draw.text((text_x, 10), title, font=title_font, fill=BLACK)

    artist_font = _artist_font(now_playing.artist)
    artist = _truncate(now_playing.artist, artist_font, text_width, draw)
    draw.text((text_x, 30), artist, font=artist_font, fill=BLACK)

    face = _random_face(now_playing.now_playing)
    _draw_face(draw, (text_x, 52), face, FONT_FACE, BLACK)

    plays = now_playing.track_playcount
    plays_text = f"\u266a {plays}" if plays is not None else "\u266a \u2014"
    total_number = f"{total_scrobbles:,}" if total_scrobbles is not None else "\u2014"

    plays_label_w = draw.textlength("Plays", font=FONT_STAT_LABEL)
    draw.text((stats_x, 10), "Plays", font=FONT_STAT_LABEL, fill=BLACK)
    draw.line([(stats_x, 25), (stats_x + plays_label_w, 25)], fill=BLACK, width=1)
    draw.text((stats_x, 28), plays_text, font=FONT_STAT_VALUE, fill=BLACK)

    total_label_w = draw.textlength("Total", font=FONT_STAT_LABEL)
    draw.text((stats_x, 53), "Total", font=FONT_STAT_LABEL, fill=BLACK)
    draw.line([(stats_x, 68), (stats_x + total_label_w, 68)], fill=BLACK, width=1)
    _draw_three_quarter_dot(draw, stats_x + 7, 80, 7)
    draw.text((stats_x + 18, 71), total_number, font=FONT_STAT_VALUE, fill=BLACK)

    mood = "now playing" if now_playing.now_playing else "last played"
    draw.line([(text_x, 100), (config.DISPLAY_WIDTH - text_x, 100)], fill=BLACK, width=1)
    draw.text((text_x, 104), mood, font=FONT_STAT, fill=BLACK)

    return img


class EinkPanel:
    def __init__(self):
        from TP_lib import epd2in13_V4
        self._epd = epd2in13_V4.EPD()
        self._partial_count = 0

    def init(self):
        self._epd.init(self._epd.FULL_UPDATE)
        self._epd.Clear(0xFF)

    def full_refresh(self, image):
        self._epd.init(self._epd.FULL_UPDATE)
        self._epd.display(self._epd.getbuffer(image))
        self._partial_count = 0

    def partial_refresh(self, image):
        self._partial_count += 1
        if self._partial_count >= config.FULL_REFRESH_EVERY_N_PARTIALS:
            self.full_refresh(image)
            return
        self._epd.init(self._epd.PART_UPDATE)
        self._epd.displayPartial(self._epd.getbuffer(image))

    def sleep(self):
        self._epd.sleep()
