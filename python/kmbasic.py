#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
KM-BASIC-Emu Ver. 1.2c
MachiKania KM-BASIC (KM-1514 / MachiKania Ver. 1.7.2) のプログラムを
Windows / Linux 上でエミュレートして実行するインタプリタ。
画面表示・キーボード入力・ファイル操作・音・タイマー割り込み・
ネットワーク (クライアント/サーバー) に対応。
CKNJ8/CKNJ12/CKNJ16 (日本語表示) と HTTPD は組み込みクラスとして実装。
BASICで書かれたクラスも読み込める。
未対応: 周辺機器I/O (GPIO/I2C/SPI/SERIAL系)、C埋め込み機能。

使い方: python3 kmbasic.py PROGRAM.BAS [--scale 3] [--mode PU|P]
キー: 矢印=移動, F=Fire, S=Start
必要: Python3 + pygame
  Windows: py -m pip install pygame-ce
  Ubuntu/WSL: sudo apt install python3-pygame fonts-noto-cjk
"""
import sys, os, re, time, random, math, socket, ssl, select

W, H = 336, 216


# MachiKania実機の8x8フォント (phyllosoma interface/fontdata.c, Copyright (C) 2022 KenKen)
import base64 as _b64
FONT8 = _b64.b64decode(
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACAz+'
    '/gwIAAAgYP7+YCAAGDx+GBgYGAAAGBgYGH48GAAAAAAAAAAAMDAwMAAAMABsbGwAAAAAAGxs/mz+'
    'bGwAGH7Yfhr+GADg5gwYMG7OAHjM2HDezHYADBgwAAAAAAAMGDAwMBgMADAYDAwMGDAA1nw4/jh8'
    '1gAAMDD8MDAAAAAAAAAAMDBgAAAA/gAAAAAAAAAAADg4AAAGDBgwYMAAfMbGxsbGfAAYOHgYGBh+'
    'AHzGBhxwwP4AfMYGPAbGfAAMHDxs/gwMAP7A+AwGzHgAPGDA/MbGfAD+xgwYMDAwAHzGxnzGxnwA'
    'fMbGfgYMeAAAMAAAADAAAAAwAAAAMDBgDBgwYDAYDAAAAP4A/gAAAGAwGAwYMGAAfMYGHDAAMAA8'
    'Zt723GA+ADhsxv7GxsYA/GZmfGZm/AA8ZsDAwGY8APhsZmZmbPgA/sDA+MDA/gD+wMD4wMDAADxm'
    'wM7GZjwAxsbG/sbGxgA8GBgYGBg8AB4MDAwMzHgAxszY8NjMxgDAwMDAwMD+AMbu/tbGxsYAxub2'
    '3s7GxgA4bMbGxmw4APzGxvzAwMAAOGzGxt5sPgD8xsb82MzGAHzGwHwGxnwAfhgYGBgYGADGxsbG'
    'xsZ8AMbGxmxsODgAxsbG1v7uxgDGxmw4bMbGAMzMzHgwMDAA/gYMOGDA/gA8MDAwMDA8AMzMePww'
    '/DAAPAwMDAwMPAAweMwAAAAAAAAAAAAAAP4AMBgMAAAAAAAAAHwMfMx+AMDA/ObG5vwAAAB8xsDG'
    'fAAGBn7Oxs5+AAAAfMb+wHwAHDYw/DAwMAAAAH7Ozn4GfMDA/ObGxsYAGAA4GBgYPAAMABwMDAzM'
    'eMDAzNjw+MwAOBgYGBgYPAAAAPy2tra2AAAA/ObGxsYAAAB8xsbGfAAAAPzm5vzAwAAAfs7OfgYG'
    'AADc5sDAwAAAAH7AfAb8ADAw/DAwNhwAAADGxsbOdgAAAMbGxmw4AAAAhra2tvwAAADGbDhsxgAA'
    'AMbGzn4GfAAA/gw4YP4APGBgwGBgPAAwMDAwMDAwAPAYGAwYGPAAYLYcAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAD/AAAAAAAA//8AAAAAAP///wAAAAD/////AAAA//////8AAP///////wD/////////////'
    '//////+AgICAgICAgMDAwMDAwMDA4ODg4ODg4ODw8PDw8PDw8Pj4+Pj4+Pj4/Pz8/Pz8/Pz+/v7+'
    '/v7+/hgYGBj/GBgYGBgYGP8AAAAAAAAA/xgYGBgYGBj4GBgYGBgYGB8YGBj/AAAAAAAAAAAAAAD/'
    'AAAAGBgYGBgYGBgDAwMDAwMDAwAAAAAfGBgYAAAAAPgYGBgYGBgYHwAAABgYGBj4AAAAAAAAAAcM'
    'GBgAAAAA4DAYGBgYGAwHAAAAGBgYMOAAAAAAAAAAAAAAAAAAAAB4aHgAeGBgYAAAAAAAAAAYGBh4'
    'AAAAAABgMBgAAAAAMAAAAAD+Bgb+Bgx4AAAA/Aw4MGAAAAAMGDh4GAAAADD8zAw4AAAAAPwwMPwA'
    'AAAY/Dh42AAAAGD8bGhgAAAAAHgYGPwAAAB8DHwMfAAAAACsrAw4AAAAAP4AAAAA/gYGNDgwYAAG'
    'DBg4eNgYABj+xsYGDDgAAH4YGBgYfgAY/hg4eNgYADD+NjY2NmwAGH4YfhgYGAA+ZsYMGDDgAGB+'
    '2BgYGDAAAP4GBgYG/gBs/mwMDBgwAADwAPYGDPgA/gYMGDhsxgBg/mZsYGA+AMbGZgYMGPAAPmbm'
    'PBgw4AAMeBj+GBjwAADW1tYMGPAAfAD+GBgwYAAwMDg8NjAwABgY/hgYMGAAAHwAAAAA/gAAfgZs'
    'GDZgABh+DBg8fhgABgYGDBgwYAAwGAzGxsbGAMDA/sDAwH4AAP4GBgwYcAAAMHjMBgYAABgY/hjb'
    '2xgA/gYGbDgwGAAAPAA8AHwGAAwYMGDM/AYAAjY8GDxswAAA/jD+MDA+ADAw/jY8MDAAAHgYGBgY'
    '/gD+Bgb+Bgb+AHwA/gYMGDAAxsbGBgYMOABsbGxubmzIAGBgYGZseHAAAP7GxsbG/gAA/sbGBgw4'
    'AADwBgYMGPAAGMxgAAAAAABw2HAAAAAAAAAA/wAA/wAAGBgfGBgfGBgYGP8YGP8YGBgY+BgY+BgY'
    'AQMHDx8/f/+AwODw+Pz+//9/Px8PBwMB//78+PDgwIAQOHz+/jh8AGz+/v58OBAAEDh8/nw4EAA4'
    'OP7+1hB8AAA8fn5+fjwAAHzGxsbGfAADBgwYMGDAgIDAYDAYDAYDg8ZsODhsxoP+trb+hoaGAMD+'
    '2H5Y/hgAfmZ+Zn5mxgD+xsb+xsb+AAbvpv+i/woGADhsxnw0bAD8bP5u9uxseAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA='
)

# ---------------- palette ----------------
def default_palette():
    pal = []
    for i in range(256):
        if i < 8:
            b = 255 if i & 1 else 0
            r = 255 if i & 2 else 0
            g = 255 if i & 4 else 0
        elif i < 16:
            j = i - 8
            b = 128 if j & 1 else 0
            r = 128 if j & 2 else 0
            g = 128 if j & 4 else 0
        else:
            r = g = b = 255
        pal.append((r, g, b))
    return pal

# ---------------- display ----------------
def fmt_value(v):
    if isinstance(v, float):
        return '%.6g' % v
    return str(v)

class Display:
    def __init__(self, headless=False, scale=3, frameskip=1, mode='PU'):
        global W, H
        self.mode = mode.upper()
        if self.mode == 'P':
            W, H = 320, 240
        else:
            self.mode = 'PU'
            W, H = 336, 216
        self.pal = default_palette()
        self.headless = headless
        self.scale = scale
        self.frameskip = max(1, frameskip)
        self._frame = 0
        self.keys = 0
        self.key_time = {}
        self.point = (0, 0)
        self.text_x = 0
        self.text_y = 0
        self.any_key = False
        self.text_color = 7
        self.gcolor = 7
        self.bgcolor = (0, 0, 0)
        self.graphic_mode = False
        self.text_width = 40 if self.mode == 'P' else 42
        self.text_rows = 30 if self.mode == 'P' else 27
        self.tvram = [[32] * 64 for _ in range(30)]
        self.pcg = {}
        self.screen = None
        self.led = None
        self.display_off = False
        self.title_file = ''
        self.pg = None
        self.closed = False
        self._font_cache = {}
        self._init_pygame()
        self.img = self.pg.Surface((W, H))
        self.img.fill((0, 0, 0))
        if not headless:
            self._open_window()

    def _init_pygame(self):
        os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT', '1')
        if self.headless:
            os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
            os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')
        try:
            import pygame
        except ImportError:
            print('pygame がインストールされていません。')
            print('Windows: py -m pip install pygame-ce')
            print('Ubuntu/WSL: sudo apt install python3-pygame')
            raise SystemExit(1)
        self.pg = pygame
        pygame.mixer.pre_init(22050, -16, 1, 512)
        pygame.init()
        pygame.key.set_repeat(400, 50)
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(22050, -16, 1, 512)
            self._sound_ch = pygame.mixer.Channel(0)
            self._music_ch = pygame.mixer.Channel(1)
            self._wave_ch = pygame.mixer.Channel(2)
        except Exception:
            self._sound_ch = None
            self._music_ch = None
            self._wave_ch = None
        self._sound_cache = {}
        # MUSIC (ABC notation) の状態: Q:1/4=90, L:1/8, K:C が初期値
        self._music_q = 160
        self._music_l = 20
        self._music_key = 49
        self._music_segments = []  # (終了時刻, 音符数, 開始時刻)

    def update_title(self):
        if not self.screen:
            return
        t = 'KM-BASIC-Emu Ver. 1.2c    ' + getattr(self, 'title_file', '')
        if getattr(self, 'led', None) is not None:
            t += '    LED : \u25ef [ON]' if self.led else '    LED : \u2b24 [OFF]'
        self.pg.display.set_caption(t)

    def _open_window(self):
        pygame = self.pg
        self.screen = pygame.display.set_mode((W * self.scale, H * self.scale))
        self.update_title()
        self.refresh(force=True, always=True)

    def poll_events(self):
        if not self.screen:
            return
        pg = self.pg
        keymap = {pg.K_UP: 1, pg.K_DOWN: 2, pg.K_LEFT: 4, pg.K_RIGHT: 8,
                  pg.K_f: 32, pg.K_s: 16}
        for e in pg.event.get():
            if e.type == pg.QUIT:
                self.closed = True
            elif e.type == pg.WINDOWFOCUSLOST:
                self.keys = 0
            elif e.type == pg.KEYDOWN:
                self.any_key = True
                if e.key in keymap:
                    self.keys |= keymap[e.key]
                    self.key_time[keymap[e.key]] = time.time()
                vkmap = {pg.K_F1:0x70,pg.K_F2:0x71,pg.K_F3:0x72,pg.K_F4:0x73,pg.K_F5:0x74,pg.K_F6:0x75,pg.K_F7:0x76,pg.K_F8:0x77,pg.K_F9:0x78,pg.K_F10:0x79,pg.K_F11:0x7A,pg.K_F12:0x7B,pg.K_LEFT:0x25,pg.K_UP:0x26,pg.K_RIGHT:0x27,pg.K_DOWN:0x28,pg.K_ESCAPE:0x1B,pg.K_RETURN:0x0D,pg.K_BACKSPACE:0x08,pg.K_DELETE:0x2E,pg.K_HOME:0x24,pg.K_END:0x23,pg.K_PAGEUP:0x21,pg.K_PAGEDOWN:0x22}
                vk = vkmap.get(e.key, 0)
                asc = ord(e.unicode) if getattr(e,'unicode','') and len(e.unicode)==1 and ord(e.unicode)>=32 else (13 if e.key==pg.K_RETURN else 8 if e.key==pg.K_BACKSPACE else 27 if e.key==pg.K_ESCAPE else 0)
                if not vk and 97<=e.key<=122: vk = e.key-32
                if not vk and 48<=e.key<=57: vk = e.key
                mod = 0
                if e.mod & pg.KMOD_SHIFT: mod |= 1
                if e.mod & pg.KMOD_CTRL: mod |= 2
                if e.mod & pg.KMOD_ALT: mod |= 4
                if not hasattr(self,'key_queue'): self.key_queue=[]
                self.key_queue.append(asc | (vk<<8) | (mod<<16))
            elif e.type == pg.KEYUP:
                if e.key in keymap:
                    self.keys &= ~keymap[e.key]

    def _close(self):
        self.closed = True
        if self.screen:
            self.pg.quit()
            self.screen = None

    def refresh(self, force=False, always=False):
        if self.headless or not self.screen:
            return
        if getattr(self, 'display_off', False):
            self._dirty = True
            self.poll_events()
            return
        if not force:
            self._dirty = True
            return
        if not always and self.frameskip > 1:
            self._frame += 1
            if self._frame % self.frameskip != 0:
                self._dirty = True
                return
        now = time.time()
        if not always and now - getattr(self, '_last_refresh', 0) < 1 / 60:
            self._dirty = True
            return
        self._dirty = False
        self._last_refresh = now
        pg = self.pg
        surf = self.img
        if self.scale != 1:
            surf = pg.transform.scale(surf, (W * self.scale, H * self.scale))
        self.screen.blit(surf, (0, 0))
        pg.display.flip()
        self.poll_events()

    def pump(self, seconds):
        end = time.time() + seconds
        self.refresh(force=True)
        while not self.closed and time.time() < end:
            time.sleep(min(0.01, max(0, end - time.time())))
            self.poll_events()
            if getattr(self, '_dirty', False):
                self.refresh(force=True)
        if getattr(self, '_dirty', False):
            self.refresh(force=True)

    # 調号テーブル (ファームウェア music.c の g_keys と同じ値。
    # A,B,C,D,E,F,G の順の周波数指定値、2048が440Hz)
    _MUSIC_KEYS = [
        1933,1722,3251,2896,2580,2435,2170,
        1933,1825,3251,2896,2580,2435,2170,
        1933,1825,3251,2896,2734,2435,2170,
        2048,1825,3251,2896,2734,2435,2170,
        2048,1825,3251,3067,2734,2435,2170,
        2048,1825,3251,3067,2734,2435,2299,
        2048,1825,3444,3067,2734,2435,2299,
        2048,1825,3444,3067,2734,2580,2299,
        2048,1933,3444,3067,2734,2580,2299,
        2048,1933,3444,3067,2896,2580,2299,
        2170,1933,3444,3067,2896,2580,2299,
        2170,1933,3444,3251,2896,2580,2299,
        2170,1933,3444,3251,2896,2580,2435,
        2170,1933,3650,3251,2896,2580,2435,
        2170,1933,3650,3251,2896,2734,2435]
    _MUSIC_KEYNAMES = {
        'A#m':0,'D#m':7,'G#m':14,'C#m':21,'F#m':28,'Bbm':84,'Ebm':91,'Abm':98,
        'C#':0,'F#':7,'Bm':35,'Em':42,'Am':49,'Dm':56,'Gm':63,'Bb':63,
        'Cm':70,'Eb':70,'Fm':77,'Ab':77,'Db':84,'Gb':91,'Cb':98,
        'B':14,'E':21,'A':28,'D':35,'G':42,'C':49,'F':56}

    def _make_tone_sound(self, notes):
        # notes: [(周波数指定値(0=無音), 長さ[1/60秒]), ...] から矩形波を作る
        import array
        rate, _fmt, channels = self.pg.mixer.get_init()
        pcm = array.array('h')
        for fval, dur in notes:
            n = int(rate * dur / 60)
            if not fval:
                pcm.extend([0] * n * channels)
                continue
            step = (440.0 * 2048 / fval) / rate
            phase = 0.0
            for _i in range(n):
                v = 6000 if phase < 0.5 else -6000
                pcm.extend([v] * channels)
                phase = (phase + step) % 1.0
        return self.pg.mixer.Sound(buffer=pcm.tobytes())

    def play_music(self, text):
        # MUSIC: ABC notation 文字列を解析してキューに積む
        if not self._music_ch:
            return
        notes = []
        i = 0
        while i < len(text):
            b = text[i]
            if i + 1 < len(text) and text[i + 1] == ':':
                i += 2
                if b == 'L':
                    m = re.match(r'(\d+)/(\d+)', text[i:])
                    if m:
                        self._music_l = self._music_q * int(m.group(1)) // int(m.group(2))
                        i += m.end()
                elif b == 'Q':
                    m = re.match(r'[^=]*=(\d+)', text[i:])
                    if m:
                        q = int(m.group(1))
                        self._music_q = (320 if q < 48 else 288 if q < 53 else
                            256 if q < 60 else 224 if q < 70 else 192 if q < 83 else
                            160 if q < 102 else 128 if q < 132 else 96 if q < 188 else 64)
                        self._music_l = self._music_q >> 3
                        i += m.end()
                elif b == 'K':
                    for name in sorted(self._MUSIC_KEYNAMES, key=len, reverse=True):
                        if text.startswith(name, i):
                            self._music_key = self._MUSIC_KEYNAMES[name]
                            i += len(name)
                            break
                elif b == 'M':
                    m = re.match(r'[\d/]+', text[i:])
                    if m:
                        i += m.end()
                continue
            if b in 'ABCDEFGabcdefgz':
                i += 1
                if b == 'z':
                    tone = 0
                    natural = 0
                elif b <= 'G':
                    tone = self._MUSIC_KEYS[self._music_key + ord(b) - 65]
                    natural = self._MUSIC_KEYS[49 + ord(b) - 65]
                else:
                    tone = self._MUSIC_KEYS[self._music_key + ord(b) - 97] >> 1
                    natural = self._MUSIC_KEYS[49 + ord(b) - 97] >> 1
                while i < len(text) and text[i] == "'":
                    i += 1
                    tone >>= 1
                while i < len(text) and text[i] == ',':
                    i += 1
                    tone <<= 1
                    natural <<= 1
                if i < len(text) and text[i] == '^':
                    i += 1
                    tone = (tone * 1933) >> 11
                elif i < len(text) and text[i] == '_':
                    i += 1
                    tone = (tone * 69433) >> 16
                elif i < len(text) and text[i] == '=':
                    i += 1
                    tone = natural
                m = re.match(r'\d+', text[i:])
                if m:
                    length = self._music_l * int(m.group(0))
                    i += m.end()
                else:
                    length = self._music_l
                if i < len(text) and text[i] == '/':
                    i += 1
                    m = re.match(r'\d+', text[i:])
                    if m:
                        length //= int(m.group(0))
                        i += m.end()
                notes.append((tone, max(1, length)))
                continue
            i += 1  # 空白や | などは読み飛ばす
        if not notes:
            return
        snd = self._make_tone_sound(notes)
        dur = sum(d for _t, d in notes) / 60.0
        now = time.time()
        start = max(now, self._music_segments[-1][0] if self._music_segments else now)
        self._music_segments.append((start + dur, len(notes), start))
        if self._music_ch.get_busy():
            self._music_ch.queue(snd)
        else:
            self._music_ch.play(snd)

    def music_remaining(self):
        now = time.time()
        self._music_segments = [s for s in self._music_segments if s[0] > now]
        total = 0
        for end, count, start in self._music_segments:
            if start <= now < end:
                total += max(1, int(count * (end - now) / (end - start)))
            else:
                total += count
        return total

    def play_sound(self, items, repeat):
        # SOUND: DATA列 (上位16bit=長さ[1/60秒], 下位16bit=周波数指定
        # 2048が440Hzで値が大きいほど低い) を矩形波で再生する
        if not self._sound_ch or not items:
            return
        key = (tuple(items), repeat)
        snd = self._sound_cache.get(key)
        if snd is None:
            notes = [((v & 0xFFFF), (v >> 16) & 0xFFFF)
                     for _ in range(max(1, repeat)) for v in items]
            snd = self._make_tone_sound(notes)
            self._sound_cache[key] = snd
        self._sound_ch.stop()
        self._sound_ch.play(snd)

    def play_wave(self, path, start=0):
        # PLAYWAVE: WAVファイル (モノラル8bit想定) を再生。空文字で停止
        if not getattr(self, '_wave_ch', None):
            return
        if not path:
            self._wave_ch.stop(); self._wave_total = 0; return
        import wave as wavemod, array
        # 実機 (music.c set_wave) と同じく、開けないファイルは
        # File error、モノラル8bit 15700-16000Hz以外は
        # WAVE format error で停止する
        try:
            w = wavemod.open(path, 'rb')
            nch, sw, rate, nframes = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
            raw = w.readframes(nframes); w.close()
        except Exception:
            self._wave_ch.stop(); self._wave_total = 0
            raise RuntimeError('File error')
        if nch != 1 or sw != 1 or not (15700 <= rate <= 16000):
            self._wave_ch.stop(); self._wave_total = 0
            raise RuntimeError('WAVE format error')
        samples = [(b - 128) * 128 for b in raw]
        self._wave_total = len(samples)
        self._wave_rate = rate
        start = max(0, min(int(start), len(samples)))
        self._wave_start = start
        mrate, _fmt, mch = self.pg.mixer.get_init()
        pcm = array.array('h')
        for i in range(int((len(samples)-start) * mrate / rate)):
            v = samples[start + int(i * rate / mrate)]
            pcm.extend([v] * mch)
        snd = self.pg.mixer.Sound(buffer=pcm.tobytes())
        self._wave_ch.stop()
        # 位置の時計は変換が終わって実際に鳴り始める時点から
        self._wave_t0 = time.time()
        self._wave_ch.play(snd)

    def wave_pos(self):
        total = getattr(self, '_wave_total', 0)
        if not total:
            return 0
        pos = self._wave_start + int((time.time() - self._wave_t0) * self._wave_rate)
        return min(pos, total)

    def color(self, c):
        if c is None or c < 0:
            return None
        return self.pal[c & 255]

    def _rect(self, x1, y1, x2, y2, col):
        if col is None:
            return
        xa, xb = min(x1, x2), max(x1, x2)
        ya, yb = min(y1, y2), max(y1, y2)
        self.img.fill(col, (xa, ya, xb - xa + 1, yb - ya + 1))

    def _pset(self, x, y, col):
        if col is not None and 0 <= x < W and 0 <= y < H:
            self.img.set_at((x, y), col)

    def gcls(self, c=8):
        self._dirty = True
        self.img.fill(self.color(c))
        # 実機ではGCLSでテキストは消えないので再描画する
        for yy in range(self.text_rows):
            for xx in range(self.text_width):
                code = self.tvram[yy][xx]
                if code != 32:
                    self.img.blit(self.glyph(chr(code), self.text_color), (xx * 8, yy * 8))

    def boxfill(self, x1, y1, x2, y2, c):
        self._dirty = True
        self._rect(x1, y1, x2, y2, self.color(c))

    def circle(self, x, y, r, c, filled):
        self._dirty = True
        if r >= 0:
            self.pg.draw.circle(self.img, self.color(c), (x, y), r,
                                0 if filled else 1)

    def line(self, x1, y1, x2, y2, c):
        self._dirty = True
        # 実機のように斜めでも途切れない線 (supercover)
        col = self.color(c)
        dx = abs(x2 - x1)
        dy = abs(y2 - y1)
        steps = max(dx, dy)
        if steps == 0:
            self._pset(x1, y1, col)
            return
        prev = None
        for i in range(steps + 1):
            x = round(x1 + (x2 - x1) * i / steps)
            y = round(y1 + (y2 - y1) * i / steps)
            if prev is not None and x != prev[0] and y != prev[1]:
                # 斜め移動の角を埋める
                self._pset(x, prev[1], col)
            self._pset(x, y, col)
            prev = (x, y)

    def putbmp(self, x, y, w, h, data):
        self._dirty = True
        for j in range(h):
            for i in range(w):
                idx = j * w + i
                if idx >= len(data):
                    return
                c = data[idx]
                if c == 0:
                    continue
                self._pset(x + i, y + j, self.pal[c & 255])

    def font(self, size):
        if size in self._font_cache:
            return self._font_cache[size]
        candidates = [
            '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',
            '/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc',
            '/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc',
            'C:/Windows/Fonts/msgothic.ttc',
            'C:/Windows/Fonts/YuGothM.ttc',
            '/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc',
        ]
        f = None
        for path in candidates:
            if os.path.exists(path):
                try:
                    f = self.pg.font.Font(path, size)
                    break
                except Exception:
                    pass
        if f is None:
            f = self.pg.font.Font(None, size)
        self._font_cache[size] = f
        return f

    def text(self, x, y, s, fg, bg, size=12, char_w=None):
        # 1文字ずつ char_w 幅で描く (CKNJ12: 全角12px, GPRINT: 8px)
        # 右端を超えたら次の行へ折り返す (実機CKNJ)
        self._dirty = True
        cx, cy = x, y
        for ch in s:
            wch = char_w if char_w else (size if ord(ch) > 127 else size // 2)
            if cx + wch > W:
                cx = 0
                cy += size
            if bg is not None and bg >= 0:
                self._rect(cx, cy, cx + wch - 1, cy + size - 1, self.color(bg))
            if ch != ' ':
                surf = self.font(size).render(ch, True, self.color(fg))
                self.img.blit(surf, (cx, cy - 1))
            cx += wch
        self.point = (cx, cy)
        return cx

    def print_text(self, s, newline=True):
        # Type PU テキスト画面 42文字 x 27行 (8x8ドット)
        for ch in s:
            if ch == '\n':
                self.text_x = 0
                self.text_y += 1
            elif 0x80 <= ord(ch) <= 0xFF:
                # 半角カナ/記号コードは実機フォントで1セル
                if self.text_x >= self.text_width:
                    self.text_x = 0
                    self.text_y += 1
                if self.text_y >= self.text_rows:
                    self._scroll_text()
                self.img.blit(self.glyph(ch, self.text_color),
                               (self.text_x * 8, self.text_y * 8))
                self.tvram[self.text_y][self.text_x] = ord(ch)
                self.text_x += 1
            elif 0xFF61 <= ord(ch) <= 0xFF9F:
                # 半角カナ: 実機フォント (JIS X 0201) で1セル
                if self.text_x >= self.text_width:
                    self.text_x = 0
                    self.text_y += 1
                if self.text_y >= self.text_rows:
                    self._scroll_text()
                self.img.blit(self.glyph(chr(ord(ch) - 0xFF61 + 0xA1), self.text_color),
                               (self.text_x * 8, self.text_y * 8))
                self.tvram[self.text_y][self.text_x] = ord(ch) - 0xFF61 + 0xA1
                self.text_x += 1
            elif ord(ch) > 127:
                if self.text_x >= self.text_width - 1:
                    self.text_x = 0
                    self.text_y += 1
                if self.text_y >= self.text_rows:
                    self._scroll_text()
                self._rect(self.text_x * 8, self.text_y * 8,
                           self.text_x * 8 + 15, self.text_y * 8 + 7,
                           self.color(8))
                surf = self.font(9).render(ch, True, self.color(self.text_color))
                self.img.blit(surf, (self.text_x * 8, self.text_y * 8 - 1))
                self.text_x += 2
            else:
                if self.text_x >= self.text_width:
                    self.text_x = 0
                    self.text_y += 1
                if self.text_y >= self.text_rows:
                    self._scroll_text()
                self._rect(self.text_x * 8, self.text_y * 8,
                           self.text_x * 8 + 7, self.text_y * 8 + 7,
                           self.color(8) if self.graphic_mode else self.bgcolor)
                if ch != ' ':
                    self.img.blit(self.glyph(ch, self.text_color, 8 if self.graphic_mode else self.bgcolor),
                                   (self.text_x * 8, self.text_y * 8))
                self.tvram[self.text_y][self.text_x] = ord(ch)
                self.text_x += 1
        if newline:
            # 最下行での改行では即スクロールしない (次に文字を出すとき)
            self.text_x = 0
            self.text_y += 1
        self.refresh()

    def glyph(self, ch, fg=7, bg=8):
        if not hasattr(self, '_glyph_cache'):
            self._glyph_cache = {}
        key = (ch, fg, bg, self.pcg.get(ord(ch)) if len(ch) == 1 else None)
        if key in self._glyph_cache:
            return self._glyph_cache[key]
        g = self.pg.Surface((8, 8))
        g.fill(bg if isinstance(bg, tuple) else self.color(bg))
        code_ = ord(ch)
        if code_ in self.pcg:
            for j in range(8):
                bits = self.pcg[code_][j]
                for i in range(8):
                    if bits & (0x80 >> i):
                        g.set_at((i, j), self.color(fg))
        elif code_ < 256:
            for j in range(8):
                bits = FONT8[code_ * 8 + j]
                for i in range(8):
                    if bits & (0x80 >> i):
                        g.set_at((i, j), self.color(fg))
        self._glyph_cache[key] = g
        return g

    def text8(self, x, y, s, fg, bg):
        # GPRINT用: 実機と同じ8x8フォントで描く (bg=-1は背景透過)
        self._dirty = True
        cx = x
        for ch in s:
            if ord(ch) < 256:
                if bg is not None and bg >= 0:
                    self.img.blit(self.glyph(ch, fg, bg), (cx, y))
                else:
                    g = self.glyph(ch, fg, 8).copy()
                    g.set_colorkey(self.color(8))
                    self.img.blit(g, (cx, y))
            cx += 8
        return cx

    def _scroll_text(self):
        self.img.blit(self.img.subsurface((0, 8, W, H - 8)).copy(), (0, 0))
        self._rect(0, H - 8, W - 1, H - 1, self.color(8))
        self.tvram = self.tvram[1:] + [[32] * 64]
        self.text_y = self.text_rows - 1

    def hit_any_key(self):
        self.display_off = False
        self.print_text('')
        self.print_text('Hit Any Key')
        if self.headless or not self.screen:
            return
        self.any_key = False
        self.text_color = 7
        self.gcolor = 7
        self.bgcolor = (0, 0, 0)
        self.graphic_mode = False
        self.refresh(force=True, always=True)
        while not self.any_key and not self.closed:
            self.poll_events()
            time.sleep(0.01)

# ---------------- tokenizer ----------------
TOKEN_RE = re.compile(r'''
    \s*(?:
      (?P<str>"[^"]*")
    | (?P<num>0[xX][0-9A-Fa-f]+|\$[0-9A-Fa-f]+|\d+\.\d+|\d+|&[Hh][0-9A-Fa-f]+)
    | (?P<op><=|>=|==|!=|>>|<<|::|[+\-*/%=<>()<>,:$.;])
    | (?P<name>[A-Za-z_][A-Za-z0-9_]*[$#]?)
    )''', re.X)

def tokenize(s):
    toks = []
    pos = 0
    while pos < len(s):
        if s[pos].isspace():
            pos += 1
            continue
        m = TOKEN_RE.match(s, pos)
        if not m:
            raise SyntaxError(f'tokenize error: {s[pos:]!r} in {s!r}')
        pos = m.end()
        if m.group('str') is not None:
            sval = m.group('str')[1:-1]
            sval = re.sub(r'\\X([0-9A-Fa-f]{2})', lambda mm: chr(int(mm.group(1), 16)), sval)
            sval = sval.replace('\\r', '\r').replace('\\n', '\n').replace('\\t', '\t')
            toks.append(('str', sval))
        elif m.group('num') is not None:
            v = m.group('num')
            if v.startswith('$'):
                toks.append(('num', int(v[1:], 16)))
            elif v.startswith('&'):
                toks.append(('num', int(v[2:], 16)))
            elif v[:2] in ('0x', '0X'):
                toks.append(('num', int(v, 16)))
            elif '.' in v:
                toks.append(('num', float(v)))
            else:
                toks.append(('num', int(v)))
        elif m.group('op') is not None:
            toks.append(('op', m.group('op')))
        else:
            toks.append(('name', m.group('name').upper()))
    toks.append(('end', ''))
    return toks

def split_colons(line):
    parts, cur, in_str = [], '', False
    i = 0
    while i < len(line):
        ch = line[i]
        if ch == '"':
            in_str = not in_str
        if ch == ':' and not in_str:
            if i + 1 < len(line) and line[i + 1] == ':':
                cur += '::'
                i += 2
                continue
            parts.append(cur)
            cur = ''
            i += 1
            continue
        cur += ch
        i += 1
    parts.append(cur)
    # REM 以降はコメントとして分割しない
    merged = []
    for p in parts:
        if re.match(r'REM(\s|$)', p.strip(), re.I):
            # REM以降は行末までコメント
            if not merged:
                merged.append(p)
            break
        merged.append(p)
    return [p.strip() for p in merged if p.strip()]

# 実機コンパイラの予約語 (phyllosoma globalvars.c g_reserved_words)
# USEVAR/FIELD/STATICの宣言名とLABEL名には使えない
_RESERVED_WORDS = frozenset([
    'ABS', 'ACOS', 'ALIGN4', 'ANALOG', 'ARGS', 'ASC', 'ASIN', 'ATAN', 'ATAN2', 'BGCOLOR', 'BOXFILL',
    'BREAK', 'CALL', 'CDATA', 'CEIL', 'CHR', 'CIRCLE', 'CIRCLEFILL', 'CLASSCODE', 'CLEAR', 'CLS',
    'COLOR', 'CONTINUE', 'CORETIMER', 'COS', 'COSH', 'CREAD', 'CURSOR', 'DATA', 'DATAADDRESS', 'DEBUG',
    'DEC', 'DELAYMS', 'DELAYUS', 'DELETE', 'DIM', 'DNS', 'DO', 'DRAWCOUNT', 'ELSE', 'ELSEIF', 'END',
    'ENDIF', 'EXEC', 'EXP', 'FABS', 'FCLOSE', 'FEOF', 'FFIND', 'FGET', 'FGETC', 'FIELD', 'FILE',
    'FINFO', 'FINPUT', 'FLEN', 'FLOAT', 'FLOOR', 'FMOD', 'FOPEN', 'FOR', 'FPRINT', 'FPUT', 'FPUTC',
    'FREMOVE', 'FRENAME', 'FSEEK', 'FUNCADDRESS', 'GCLS', 'GCOLOR', 'GETDIR', 'GETTIME', 'GOSUB',
    'GOTO', 'GPALETTE', 'GPRINT', 'HEX', 'I2C', 'I2CERROR', 'I2CREAD', 'I2CREADDATA', 'I2CWRITE',
    'I2CWRITEDATA', 'IDLE', 'IF', 'IFCONFIG', 'IN', 'IN16', 'IN8H', 'IN8L', 'INKEY', 'INPUT', 'INT',
    'INTERRUPT', 'KEYS', 'LABEL', 'LEN', 'LET', 'LINE', 'LOG', 'LOG10', 'LOOP', 'METHOD', 'MKDIR',
    'MODF', 'MUSIC', 'NEW', 'NEXT', 'NOT', 'NTP', 'OPTION', 'OUT', 'OUT16', 'OUT8H', 'OUT8L',
    'PALETTE', 'PCG', 'PEEK', 'PEEK16', 'PEEK32', 'PI', 'PLAYWAVE', 'POINT', 'POKE', 'POKE16',
    'POKE32', 'POW', 'PRINT', 'PRIVATE', 'PSET', 'PUBLIC', 'PUTBMP', 'PWM', 'READ', 'READKEY', 'REM',
    'RESTORE', 'RETURN', 'RND', 'SCROLL', 'SERIAL', 'SERIALIN', 'SERIALOUT', 'SETDIR', 'SETTIME',
    'SGN', 'SIN', 'SINH', 'SOUND', 'SPI', 'SPIREAD', 'SPIREADDATA', 'SPISWAPDATA', 'SPIWRITE',
    'SPIWRITEDATA', 'SPRINTF', 'SQRT', 'STATIC', 'STEP', 'STOP', 'STRCMP', 'STRFTIME', 'STRNCMP',
    'SYSTEM', 'TAN', 'TANH', 'TCPACCEPT', 'TCPCLIENT', 'TCPCLOSE', 'TCPRECEIVE', 'TCPSEND',
    'TCPSERVER', 'TCPSTATUS', 'THEN', 'TIMER', 'TLSCLIENT', 'TO', 'TVRAM', 'UNTIL', 'USECLASS',
    'USEGRAPHIC', 'USEPCG', 'USETIMER', 'USEVAR', 'VAL', 'VAR', 'WAIT', 'WAVE', 'WEND', 'WHILE',
    'WIDTH', 'WIFIERR'])

# ---------------- program ----------------
class Program:
    def __init__(self, path):
        self.path = path
        self.dir = os.path.dirname(os.path.abspath(path))
        data = open(path, 'rb').read()
        text = None
        for enc in ('utf-8', 'euc_jp', 'shift_jis'):
            try:
                text = data.decode(enc)
                break
            except UnicodeDecodeError:
                continue
        if text is None:
            text = data.decode('utf-8', 'replace')
        raw_lines = text.splitlines()
        self.stmts = []      # (text, lineno)
        self.labels = {}
        self.cdata = {}      # label -> bytes
        self.cdata_order = []
        self.cdata_stream = []  # (stmt位置, bytes) DATA列への挿入用
        i = 0
        cur_label = None
        while i < len(raw_lines):
            line = raw_lines[i].strip()
            lineno = i + 1
            i += 1
            if not line:
                continue
            up = line.upper()
            if up.startswith('CDATA'):
                # 継続行を集める
                data = line[5:].strip()
                while data.endswith(',') and i < len(raw_lines):
                    data += raw_lines[i].strip()
                    i += 1
                vals = []
                for v in data.rstrip(',').split(','):
                    v = v.strip()
                    if not v:
                        continue
                    if v.startswith('$'):
                        vals.append(int(v[1:], 16))
                    elif v.lower().startswith('0x'):
                        vals.append(int(v, 16))
                    else:
                        vals.append(int(v, 10))
                b = bytes(v & 255 for v in vals)
                if cur_label:
                    self.cdata[cur_label] = b
                self.cdata_stream.append((len(self.stmts), b))
                continue
            if up.startswith('DATA') and line.rstrip().endswith(','):
                # DATA継続行 (末尾カンマ) を集める
                while line.rstrip().endswith(',') and i < len(raw_lines):
                    line += raw_lines[i].strip()
                    i += 1
            if up.startswith('REM ') or up == 'REM':
                continue
            parts = split_colons(line)
            # IF ... THEN 文1:文2 は文2も条件付き (KM-BASIC)
            merged_parts = []
            for part in parts:
                if merged_parts and re.match(r'IF\b', merged_parts[-1], re.I) and re.search(r'\bTHEN\b.+', merged_parts[-1], re.I):
                    merged_parts[-1] += ':' + part
                else:
                    merged_parts.append(part)
            for part in merged_parts:
                m = re.match(r'LABEL\s+(\w+)', part, re.I)
                if m:
                    cur_label = m.group(1).upper()
                    self.labels[cur_label] = len(self.stmts)
                    if cur_label not in self.cdata_order:
                        self.cdata_order.append(cur_label)
                self.stmts.append((part, lineno))
        self._match_blocks()
        self.declared_vars = set()
        for text, _ln in self.stmts:
            m = re.match(r'(?:USEVAR|VAR|FIELD|STATIC)\s+(?:(?:PUBLIC|PRIVATE)\s+)?(.+)', text, re.I)
            if m:
                for n in m.group(1).split(','):
                    n = n.strip().upper().rstrip('$#')
                    if n: self.declared_vars.add(n)
        # DATA値とラベル位置
        self.data_values = []
        self.data_label_index = {}
        def split_data(s):
            parts, cur, in_str = [], '', False
            for ch in s:
                if ch == '"':
                    in_str = not in_str
                    cur += ch
                elif ch == ',' and not in_str:
                    parts.append(cur)
                    cur = ''
                else:
                    cur += ch
            parts.append(cur)
            return parts
        # DATAとCDATAは実機では一つのデータ列 (READ/CREAD共通)
        cdata_at = {}
        for pos, b in self.cdata_stream:
            cdata_at.setdefault(pos, []).extend(b)
        label_pos = {}
        for name, idx in self.labels.items():
            label_pos.setdefault(idx, []).append(name)
        for i, (text, _ln) in enumerate(self.stmts):
            if i in cdata_at:
                self.data_values.extend(cdata_at[i])
            for name in label_pos.get(i, []):
                self.data_label_index[name] = len(self.data_values)
            m = re.match(r'DATA\s+(.+)', text, re.I)
            if m:
                for v in split_data(m.group(1)):
                    v = v.strip()
                    if len(v) >= 2 and v[0] == '"' and v[-1] == '"':
                        self.data_values.append(v[1:-1])
                        continue
                    try:
                        self.data_values.append(int(v[1:], 16) if v.startswith('$') else int(v, 16) if v.lower().startswith('0x') else int(v, 10))
                    except ValueError:
                        self.data_values.append(0)
        if len(self.stmts) in cdata_at:
            self.data_values.extend(cdata_at[len(self.stmts)])
        self._ast_cache = {}

    def validate_declarations(self):
        # 実機コンパイラの宣言・ラベル検査 (statements.c usevar_statement_main /
        # get_label_id / dim_statement)。実行前にまとめて確認する
        for text, lineno in self.stmts:
            up = text.upper()
            m = re.match(r'(USEVAR|FIELD|STATIC)\s+(?:(?:PUBLIC|PRIVATE)\s+)?(.+)', up)
            if m:
                for n in m.group(2).split(','):
                    name = n.strip().rstrip('$#')
                    if not name:
                        continue
                    if len(name) < 2:
                        raise RuntimeError(f'line {lineno}: {text} -> '
                                           f'{m.group(1)} requires a long name: {name}')
                    if name in _RESERVED_WORDS:
                        raise RuntimeError(f'line {lineno}: {text} -> '
                                           f'Reserved word {name} in {m.group(1)}')
                continue
            m = re.match(r'LABEL\s+(\w+)', up)
            if m:
                name = m.group(1)
                if len(name) < 2:
                    raise RuntimeError(f'line {lineno}: {text} -> '
                                       f'LABEL requires a long name: {name}')
                if name in _RESERVED_WORDS:
                    raise RuntimeError(f'line {lineno}: {text} -> '
                                       f'Reserved word {name} in LABEL')
                if name in self.declared_vars:
                    raise RuntimeError(f'line {lineno}: {text} -> '
                                       f'LABEL name {name} is already a variable')
                continue
            nostr = re.sub(r'"[^"]*"', '""', up)
            for dm in re.finditer(r'\bDIM\s+', nostr):
                seg = nostr[dm.end():]
                pos = 0
                while True:
                    nm = re.match(r'\s*([A-Za-z_]\w*[#$]?)\s*\(', seg[pos:])
                    if not nm:
                        break
                    name = nm.group(1).rstrip('$#')
                    if len(name) >= 2 and name not in self.declared_vars:
                        raise RuntimeError(f'line {lineno}: {text} -> '
                                           f'USEVAR required for variable {name}')
                    # 次元指定の括弧を読み飛ばす (中の関数呼び出しと区別する)
                    depth = 0
                    i = pos + nm.end() - 1
                    while i < len(seg):
                        if seg[i] == '(':
                            depth += 1
                        elif seg[i] == ')':
                            depth -= 1
                            if depth == 0:
                                break
                        i += 1
                    pos = i + 1
                    cm = re.match(r'\s*,', seg[pos:])
                    if not cm:
                        break
                    pos += cm.end()

    def _match_blocks(self):
        self.jump = {}        # IF/ELSEIF/ELSE -> next branch or ENDIF
        self.loop_match = {}  # DO<->LOOP, WHILE<->WEND
        stack = []
        loop_stack = []
        for idx, (text, _) in enumerate(self.stmts):
            up = text.upper()
            if re.match(r'IF\b', up) and up.rstrip().endswith('THEN'):
                stack.append([idx, []])
            elif re.match(r'ELSEIF\b', up) and stack:
                stack[-1][1].append(idx)
            elif up == 'ELSE' and stack:
                stack[-1][1].append(idx)
            elif up == 'ENDIF' and stack:
                if_idx, branches = stack.pop()
                chain = [if_idx] + branches
                for a, b in zip(chain, chain[1:]):
                    self.jump[a] = b
                self.jump[chain[-1]] = idx
                for b in branches:
                    self.jump[('end', b)] = idx
            elif re.match(r'DO\b', up):
                loop_stack.append(idx)
            elif re.match(r'LOOP\b', up) and loop_stack:
                do_idx = loop_stack.pop()
                self.loop_match[do_idx] = idx
                self.loop_match[idx] = do_idx
            elif re.match(r'FOR\b', up):
                loop_stack.append(idx)
            elif re.match(r'NEXT\b', up) and loop_stack:
                f_idx = loop_stack.pop()
                self.loop_match[f_idx] = idx
                self.loop_match[idx] = f_idx
            elif re.match(r'WHILE\b', up):
                loop_stack.append(idx)
            elif up == 'WEND' and loop_stack:
                w_idx = loop_stack.pop()
                self.loop_match[w_idx] = idx
                self.loop_match[idx] = w_idx

# ---------------- expression parser ----------------
_PARSE_CACHE = {}
_KMTRACE = bool(os.environ.get('KMTRACE'))

class ExprParser:
    def __init__(self, toks, pos=0):
        self.toks = toks
        self.pos = pos
    def peek(self):
        return self.toks[self.pos]
    def next(self):
        t = self.toks[self.pos]
        self.pos += 1
        return t
    def expect_op(self, op):
        t = self.next()
        if t != ('op', op):
            raise SyntaxError(f'expected {op}, got {t}')
    def parse(self):
        key = (id(self.toks), self.pos)
        hit = _PARSE_CACHE.get(key)
        if hit is not None and hit[2] is self.toks:
            node, consumed, _ = hit
            self.pos += consumed
            return node
        start = self.pos
        node = self.parse_or()
        check_expr_types(node)
        _PARSE_CACHE[(id(self.toks), start)] = (node, self.pos - start, self.toks)
        return node
    def parse_or(self):
        node = self.parse_and()
        while self.peek() == ('name', 'OR'):
            self.next()
            node = ('bin', 'OR', node, self.parse_and())
        return node
    def parse_and(self):
        node = self.parse_xor()
        while self.peek() == ('name', 'AND'):
            self.next()
            node = ('bin', 'AND', node, self.parse_xor())
        return node
    def parse_xor(self):
        node = self.parse_eq()
        while self.peek() == ('name', 'XOR'):
            self.next()
            node = ('bin', 'XOR', node, self.parse_eq())
        return node
    def parse_eq(self):
        # 公式の優先順位: < <= > >= が = != より先 (operators.c)
        node = self.parse_rel()
        while self.peek()[0] == 'op' and self.peek()[1] in ('=', '==', '!='):
            op = self.next()[1]
            if op == '==':
                op = '='
            node = ('bin', op, node, self.parse_rel())
        return node
    def parse_rel(self):
        node = self.parse_shift()
        while self.peek()[0] == 'op' and self.peek()[1] in ('<', '>', '<=', '>='):
            op = self.next()[1]
            node = ('bin', op, node, self.parse_shift())
        return node
    def parse_shift(self):
        node = self.parse_add()
        while self.peek() in (('op', '>>'), ('op', '<<')):
            op = self.next()[1]
            node = ('bin', op, node, self.parse_add())
        return node
    def parse_add(self):
        node = self.parse_mul()
        while self.peek() in (('op', '+'), ('op', '-')):
            op = self.next()[1]
            node = ('bin', op, node, self.parse_mul())
        return node
    def parse_mul(self):
        node = self.parse_unary()
        while self.peek() in (('op', '*'), ('op', '/'), ('op', '%')):
            op = self.next()[1]
            node = ('bin', op, node, self.parse_unary())
        return node
    def parse_unary(self):
        if self.peek() == ('op', '-'):
            self.next()
            return ('neg', self.parse_unary())
        if self.peek() == ('name', 'NOT'):
            self.next()
            return ('not', self.parse_unary())
        return self.parse_primary()
    def parse_primary(self):
        t = self.next()
        if t[0] in ('num', 'str'):
            return ('lit', t[1])
        if t == ('op', '('):
            node = self.parse()
            self.expect_op(')')
            return node
        if t[0] == 'name':
            name = t[1]
            # obj.METHOD(args) / obj.FIELD
            if self.peek() == ('op', '.'):
                self.next()
                member = self.next()[1]
                if self.peek() == ('op', '('):
                    args = self.parse_args()
                    return ('method', name, member, args)
                return ('field', name, member)
            # CLASS::STATIC
            if self.peek() == ('op', '::'):
                self.next()
                member = self.next()[1]
                if self.peek() == ('op', '('):
                    args = self.parse_args()
                    return ('staticmethod', name, member, args)
                return ('staticfield', name, member)
            if self.peek() == ('op', '('):
                args = self.parse_args()
                return ('call', name, args)
            return ('var', name)
        raise SyntaxError(f'unexpected token {t}')
    def parse_args(self):
        self.expect_op('(')
        args = []
        if self.peek() != ('op', ')'):
            args.append(self.parse())
            while self.peek() == ('op', ','):
                self.next()
                args.append(self.parse())
        self.expect_op(')')
        return args


def check_expr_types(node):
    """実機同様、整数と実数の混在演算はSyntax error。
    数値リテラルはどちらの型にもなれる。INT()は実数、FLOAT#()は整数が引数。"""
    kind = node[0]
    if kind == 'lit':
        if isinstance(node[1], str): return 'str'
        return 'float' if isinstance(node[1], float) else 'num'
    if kind == 'var':
        if node[1].endswith('#'): return 'float'
        if node[1].endswith('$'): return 'str'
        return 'int'
    if kind in ('neg', 'not'):
        return check_expr_types(node[1])
    if kind == 'bin':
        a = check_expr_types(node[2]); b = check_expr_types(node[3])
        if {a, b} == {'int', 'float'}:
            raise SyntaxError('integer and float cannot be mixed (use INT()/FLOAT#())')
        if 'float' in (a, b): return 'float'
        if 'str' in (a, b): return 'str'
        return 'int' if 'int' in (a, b) else 'num'
    if kind == 'call':
        name, args = node[1], node[2]
        atypes = [check_expr_types(a) for a in args]
        if name == 'INT' and atypes and atypes[0] == 'int':
            raise SyntaxError('INT() requires a float argument')
        if name == 'FLOAT#' and atypes and atypes[0] == 'float':
            raise SyntaxError('FLOAT#() requires an integer argument')
        if name.endswith('#'): return 'float'
        if name.endswith('$'): return 'str'
        return 'int'
    if kind in ('method', 'staticmethod'):
        for a in node[3]: check_expr_types(a)
        m = node[2]
        if m.endswith('#'): return 'float'
        if m.endswith('$'): return 'str'
        return 'int'
    if kind in ('field', 'staticfield'):
        m = node[2]
        if m.endswith('#'): return 'float'
        if m.endswith('$'): return 'str'
        return 'int'
    return 'int'

def parse_expr_list(toks, pos=0):
    p = ExprParser(toks, pos)
    vals = [p.parse()]
    while p.peek() == ('op', ','):
        p.next()
        vals.append(p.parse())
    return vals, p.pos

# ---------------- interpreter ----------------
class ReturnExc(Exception):
    def __init__(self, value=0):
        self.value = value
class EndExc(Exception):
    pass
class RebootExc(Exception):
    pass

_BUILTIN_FUNCS = frozenset(['ABS', 'ARGS', 'ASC', 'CORETIMER', 'CREAD', 'DATAADDRESS', 'DRAWCOUNT', 'FEOF', 'FGET', 'FGETC', 'FINFO', 'FLEN', 'FOPEN', 'FPUT', 'FPUTC', 'FREMOVE', 'FRENAME', 'GCOLOR', 'HTTPD', 'INKEY', 'INT', 'KEYS', 'LEN', 'MKDIR', 'MUSIC', 'NEW', 'NTP', 'PEEK', 'PLAYWAVE', 'POKE', 'READ', 'READKEY', 'RND', 'SETDIR', 'SGN', 'STRNCMP', 'SYSTEM', 'TCPACCEPT', 'TCPCLIENT', 'TCPCLOSE', 'TCPRECEIVE', 'TCPSEND', 'TCPSERVER', 'TCPSTATUS', 'TIMER', 'TLSCLIENT', 'TVRAM', 'VAL', 'WIFIERR', 'FLOAT#', 'SIN#', 'COS#', 'TAN#', 'ASIN#', 'ACOS#', 'ATAN#', 'ATAN2#', 'SQRT#', 'EXP#', 'LOG#', 'LOG10#', 'FABS#', 'FLOOR#', 'FMOD#', 'MODF#', 'READ#', 'GOSUB', 'GOSUB#', 'GOSUB$', 'HEX$', 'DEC$', 'CHR$', 'ARGS$', 'ARGS#', 'SYSTEM$', 'GETDIR$', 'FINPUT$', 'FFIND$', 'FINFO$', 'INPUT$', 'DNS$', 'IFCONFIG$', 'WIFIERR$', 'STRFTIME$', 'GETTIME$', 'READ$', 'SPRINTF$', 'IN', 'IN8H', 'IN8L', 'IN16', 'ANALOG', 'I2CREAD', 'I2CERROR', 'SPIREAD', 'SPISWAP', 'SERIALIN', 'POINT', 'PEEK16', 'PEEK32', 'POKE16', 'POKE32', 'STRCMP', 'DELAYMS', 'DELAYUS', 'VAL#', 'POW#', 'RND#', 'NOT#', 'CEIL#', 'SINH#', 'COSH#', 'TANH#'])

class Env:
    def __init__(self, interp, prog, instance=None, args=None):
        self.interp = interp
        self.prog = prog
        self.vars = {}
        self.arrays = {}
        self.instance = instance      # (classname, fields dict) or None
        self.args = args or []
    def _check_declared(self, name):
        base = name[:-1] if name[-1:] in ('$', '#') else name
        if len(base) < 2 or base in self.prog.declared_vars:
            return
        if any(k.rstrip('$#') == base for k in self.vars):
            return
        if self.instance and any(k.rstrip('$#') == base for k in self.instance[1]):
            return
        if base in self.arrays:
            return
        raise SyntaxError(f'USEVAR required for variable {base}')
    def get_var(self, name):
        if name not in _BUILTIN_FUNCS:
            self._check_declared(name)
        if name in self.vars:
            return self.vars[name]
        if not name.endswith('$'):
            # STR = address of STR$ (field declared without $)
            s = None
            if name + '$' in self.vars:
                s = self.vars[name + '$']
            elif self.instance and name + '$' in self.instance[1]:
                s = self.instance[1][name + '$']
            if s is not None:
                return self.interp.alloc_string(str(s))
        if self.instance and name in self.instance[1]:
            return self.instance[1][name]
        # STR (no $) = address of STR$ ; V$ = string at address V
        if name.endswith('$'):
            base = name[:-1]
            if base in self.arrays and isinstance(self.arrays[base][1], tuple):
                return self.interp.read_cstr(self.arrays[base][1][1])
            addr = self.vars.get(base)
            if addr is None and self.instance:
                addr = self.instance[1].get(base)
            if isinstance(addr, int) and addr:
                return self.interp.read_cstr(addr)
            return ''
        s = None
        if name + '$' in self.vars:
            s = self.vars[name + '$']
        elif self.instance and name + '$' in self.instance[1]:
            s = self.instance[1][name + '$']
        if s is not None:
            return self.interp.alloc_string(str(s))
        if name in self.arrays and isinstance(self.arrays[name][1], tuple):
            return self.arrays[name][1][1]
        return 0
    def set_var(self, name, value):
        self._check_declared(name)
        if name.endswith('#') and isinstance(value, (int, float)):
            import struct
            value = struct.unpack('<f', struct.pack('<f', float(value)))[0]
        if self.instance and name not in self.vars:
            base = name[:-1] if name.endswith('$') else name
            if name in self.instance[1] or base in self.instance[1] or base + '$' in self.instance[1]:
                self.instance[1][name] = value
                return
        self.vars[name] = value
        # 実機では A / A# / A$ は同じ変数で同時には使えない。
        # 片方への代入で他方の古い値を消す
        base = name[:-1] if name[-1:] in ('$', '#') else name
        for other in (base, base + '#', base + '$'):
            if other != name:
                self.vars.pop(other, None)

class Interpreter:
    def __init__(self, display):
        self.disp = display
        self.classes = {}       # name -> ClassDef or 'builtin:CKNJ12'
        self.statics = {}       # (class, name) -> value
        self.rng = random.Random()
        self.stmt_count = 0
        self.key_script = None  # headless test: list of (wait_count, keys)
        self.wait_count = 0
        self.max_waits = 0
        self.mem = bytearray(4 * 1024 * 1024)
        self.mem_ptr = 0x10000
        self._str_cache = {}
        self.file = None
        self.file_eof = True
        self.static_arrays = {}
        self.addr_dims = {}
        self.start_time = time.time()
        self.data_ptr = 0
        self.sock = None          # TCP/TLS client socket
        self.recv_buf = bytearray()
        self.send_queue = bytearray()
        self.wifierr = 0
        self.clock_offset = 0.0
        self.sys_clock_hz = 125000000 if display.mode == 'P' else 157500000
        self.sys_baud_mmc = 10000000
        self.sys_baud_lcd = 50000000 if display.mode == 'P' else 0
        self.sock_eof = False

    # ---- network (Pico W Wi-Fi client commands) ----
    def net_close(self):
        if self.sock is not None:
            try:
                self.sock.close()
            except Exception:
                pass
            self.sock = None
        self.recv_buf = bytearray()
        self.sock_eof = False
        return 0
    def net_connect(self, host, port, tls=False, verify=False):
        self.net_close()
        self.wifierr = 0
        try:
            raw = socket.create_connection((host, port), timeout=10)
        except socket.gaierror:
            self.wifierr = 2
            self.send_queue = bytearray()
            return 2
        except (socket.timeout, TimeoutError):
            self.wifierr = 3
            self.send_queue = bytearray()
            return 3
        except OSError:
            self.wifierr = 3
            self.send_queue = bytearray()
            return 3
        if tls:
            ctx = ssl.create_default_context()
            if not verify:
                ctx.check_hostname = False
                ctx.verify_mode = ssl.CERT_NONE
            try:
                raw = ctx.wrap_socket(raw, server_hostname=host)
            except Exception:
                raw.close()
                self.wifierr = 3
                self.send_queue = bytearray()
                return 3
        raw.setblocking(False)
        self.sock = raw
        self.sock_eof = False
        if self.send_queue:
            try:
                self.sock.sendall(bytes(self.send_queue))
            except OSError:
                self.wifierr = 1
            self.send_queue = bytearray()
        return self.wifierr
    def net_poll(self):
        if self.sock is None or self.sock_eof:
            return
        try:
            r, _, _ = select.select([self.sock], [], [], 0)
            if r:
                data = self.sock.recv(65536)
                if data:
                    self.recv_buf += data
                else:
                    self.sock_eof = True
                    self.wifierr = 1
        except (ssl.SSLWantReadError, BlockingIOError):
            pass
        except OSError:
            self.sock_eof = True
            self.wifierr = 1
    def net_send(self, data):
        if self.sock is None:
            self.send_queue += data
            return 0
        try:
            self.sock.sendall(data)
            self.wifierr = 0
        except OSError:
            self.wifierr = 1
        return self.wifierr
    def net_receive(self, addr, maxlen):
        # wait briefly for data like the real machine's polling model
        deadline = time.time() + 0.05
        while not self.recv_buf and not self.sock_eof and self.sock is not None:
            self.net_poll()
            if self.recv_buf or time.time() >= deadline:
                break
            time.sleep(0.005)
        self.net_poll()
        n = min(maxlen, len(self.recv_buf))
        if n > 0 and 0 <= addr < len(self.mem):
            chunk = bytes(self.recv_buf[:n])
            self.mem[addr:addr + n] = chunk
            del self.recv_buf[:n]
        return n
    def _send_bytes(self, args):
        v = args[0]
        if isinstance(v, str):
            data = v.encode('utf-8')
            if len(args) > 1 and int(args[1]) >= 0:
                data = data[:int(args[1])]
            return data
        addr = int(v)
        n = int(args[1]) if len(args) > 1 else 0
        return bytes(self.mem[addr:addr + n])
    def net_ntp(self):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.settimeout(5)
            s.sendto(b'\x1b' + 47 * b'\0', ('pool.ntp.org', 123))
            s.recvfrom(48)
            s.close()
            self.wifierr = 0
        except OSError:
            self.wifierr = 3
        return self.wifierr
    # ---- TCP server ----
    def net_server(self, port, mode=1):
        self.net_close_server()
        try:
            ls = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            ls.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            ls.bind(('0.0.0.0', port)); ls.listen(5); ls.setblocking(False)
        except OSError:
            self.wifierr = 3; return 3
        self.listen_sock = ls; self.server_mode = mode
        self.conns = {}; self.next_conn = 1; self.accept_queue = []
        self.wifierr = 0; return 0
    def net_close_server(self):
        if getattr(self, 'listen_sock', None):
            try: self.listen_sock.close()
            except Exception: pass
            self.listen_sock = None
        for c in getattr(self, 'conns', {}).values():
            try: c[0].close()
            except Exception: pass
        self.conns = {}
    def net_accept_poll(self):
        if not getattr(self, 'listen_sock', None):
            return
        try:
            while True:
                conn, _addr = self.listen_sock.accept()
                conn.setblocking(False)
                cid = self.next_conn; self.next_conn += 1
                self.conns[cid] = [conn, bytearray(), False]
                if self.server_mode == 0:
                    self.accept_queue.append(cid)
        except (BlockingIOError, OSError):
            pass
        for cid, c in list(self.conns.items()):
            if c[2]:
                continue
            try:
                r, _, _ = select.select([c[0]], [], [], 0)
                if r:
                    data = c[0].recv(65536)
                    if data:
                        if not c[1] and self.server_mode == 1:
                            self.accept_queue.append(cid)
                        c[1] += data
                    else:
                        c[2] = True
            except OSError:
                c[2] = True
    def net_accept(self):
        self.net_accept_poll()
        if self.accept_queue:
            return self.accept_queue.pop(0)
        return 0


    def system_statement(self, env, toks):
        vals, _ = parse_expr_list(toks, 1)
        if len(vals) < 1:
            return
        code = int(self.ev(env, vals[0]))
        if code == 202:
            raise RebootExc()
        if len(vals) < 2:
            return
        x = int(self.ev(env, vals[1]))
        if code == 201:
            self.disp.led = bool(x)
            self.disp.update_title()
        elif code == 200 and self.disp.mode == 'PU':
            # Type PU: display stop/start. Freeze window updates while stopped.
            self.disp.display_off = (x == 0)
            if not self.disp.display_off:
                self.disp.refresh(force=True, always=True)
        elif code == 50:
            self.sys_clock_hz = x
        elif code == 57:
            self.sys_baud_mmc = x
        elif code == 58:
            self.sys_baud_lcd = x
        # 51 (voltage) and 252 (free; bump allocator) need no PC action.

    def alloc(self, n):
        addr = self.mem_ptr
        self.mem_ptr += (n + 3) & ~3
        return addr
    # --- ファイルシステム (カレントフォルダ = MachiKaniaルート) ---
    def fs_root(self):
        return os.getcwd()
    def fs_resolve(self, path):
        p = str(path).replace('\\','/')
        if p.startswith('/'):
            rel = p.lstrip('/')
        else:
            cur = getattr(self,'fs_cwd','/').strip('/')
            rel = (cur + '/' + p) if cur else p
        parts=[]
        for part in rel.split('/'):
            if part in ('','.') : continue
            if part=='..':
                if parts: parts.pop()
            else: parts.append(part)
        if parts and hasattr(self,'fs_alias'):
            real = self.fs_alias.get(parts[-1].upper())
            if real: parts[-1] = real
        # 実機のSDカード (FAT) は大文字小文字を区別しないので、
        # "mozart.wav" で MOZART.WAV が開けるよう各要素を照合する
        # (新規作成で存在しない名前はそのまま使う)
        cur = self.fs_root()
        for i, part in enumerate(parts):
            cand = os.path.join(cur, part)
            if not os.path.exists(cand):
                try:
                    for name in os.listdir(cur):
                        if name.upper() == part.upper():
                            parts[i] = name
                            cand = os.path.join(cur, name)
                            break
                except OSError:
                    pass
            cur = cand
        full = os.path.join(self.fs_root(), *parts) if parts else self.fs_root()
        # カレントフォルダに無ければ、実行中 .BAS と同じフォルダも探す
        # (サンプルとデータファイルが別フォルダにある場合用)
        if parts and not os.path.exists(full) and getattr(self, 'prog_dir', None):
            cand = os.path.join(self.prog_dir, *parts)
            if not os.path.exists(cand):
                cur = self.prog_dir
                for i, part in enumerate(parts):
                    c2 = os.path.join(cur, part)
                    if not os.path.exists(c2):
                        try:
                            for name in os.listdir(cur):
                                if name.upper() == part.upper():
                                    c2 = os.path.join(cur, name); break
                        except OSError:
                            pass
                    cur = c2
                cand = cur
            if os.path.exists(cand):
                return cand, '/' + '/'.join(parts)
        return full, '/' + '/'.join(parts)
    def fs_file(self):
        return getattr(self,'fs_files',{}).get(getattr(self,'fs_active',1))

    def alloc_string(self, s):
        if s in self._str_cache:
            return self._str_cache[s]
        data = s.encode('utf-8')
        addr = self.alloc(len(data) + 1)
        self.mem[addr:addr + len(data)] = data
        self.mem[addr + len(data)] = 0
        self._str_cache[s] = addr
        return addr
    def read_cstr(self, addr):
        if not (0 <= addr < len(self.mem)):
            return ''
        end = self.mem.find(0, addr)
        if end < 0:
            end = len(self.mem)
        return bytes(self.mem[addr:end]).decode('utf-8', 'replace')

    # ----- expression evaluation -----
    def ev(self, env, node):
        kind = node[0]
        if kind == 'lit':
            return node[1]
        if kind == 'var':
            if node[1] == 'PI#':
                return 3.141592653589793
            return env.get_var(node[1])
        if kind == 'neg':
            return -self.ev(env, node[1])
        if kind == 'not':
            return 1 if int(self.ev(env, node[1])) == 0 else 0
        if kind == 'bin':
            op = node[1]
            a = self.ev(env, node[2])
            b = self.ev(env, node[3])
            if op == '+':
                if isinstance(a, str) or isinstance(b, str):
                    return str(a) + str(b)
                return a + b
            if op == '-': return a - b
            if op == '*': return a * b
            if op == '/':
                if isinstance(a, int) and isinstance(b, int):
                    return int(a / b) if b else 0
                return a / b if b else 0
            if op == '%': return a % b if b else 0
            if op == 'AND': return int(a) & int(b)
            if op == 'OR': return int(a) | int(b)
            if op == 'XOR': return int(a) ^ int(b)
            if op == '>>': return int(a) >> int(b)
            if op == '<<': return int(a) << int(b)
            if op == '=': return 1 if a == b else 0
            if op == '!=': return 1 if a != b else 0
            if op == '<': return 1 if a < b else 0
            if op == '>': return 1 if a > b else 0
            if op == '<=': return 1 if a <= b else 0
            if op == '>=': return 1 if a >= b else 0
        if kind == 'call':
            return self.call_func(env, node[1], node[2])
        if kind == 'field':
            obj = env.get_var(node[1])
            if isinstance(obj, tuple) and obj[0] == 'obj':
                return obj[2].get(node[2], 0)
            return 0
        if kind == 'method':
            obj = env.get_var(node[1])
            args = [self.ev(env, a) for a in node[3]]
            return self.call_method(env, obj, node[2], args)
        if kind == 'staticfield':
            return self.statics.get((node[1], node[2]), 0)
        if kind == 'staticmethod':
            args = [self.ev(env, a) for a in node[3]]
            return self.call_static(env, node[1], node[2], args)
        raise RuntimeError(f'bad node {node}')

    def call_func(self, env, name, argnodes):
        # field array access?
        if env.instance and '_arrays' in env.instance[1] and name in env.instance[1]['_arrays']:
            idx = [int(self.ev(env, a)) for a in argnodes]
            return self.arr_get(env.instance[1]['_arrays'][name], idx)
        # substring NAME$(i) / NAME$(i,l)
        if name.endswith('$') and name not in ('HEX$', 'DEC$', 'CHR$', 'ARGS$', 'SYSTEM$', 'GETDIR$', 'FINPUT$', 'FFIND$', 'FINFO$', 'INPUT$', 'GOSUB$', 'DNS$', 'IFCONFIG$', 'WIFIERR$', 'STRFTIME$', 'GETTIME$', 'READ$', 'SPRINTF$'):
            s = env.get_var(name)
            if isinstance(s, str) and argnodes:
                i = int(self.ev(env, argnodes[0]))
                if len(argnodes) > 1:
                    l = int(self.ev(env, argnodes[1]))
                    return s[i:i + l]
                return s[i:]
        # array access?
        if name in env.arrays:
            idx = [int(self.ev(env, a)) for a in argnodes]
            return self.arr_get(env.arrays[name], idx)
        # P(I): P holds address of int array
        pv = env.get_var(name)
        if isinstance(pv, int) and pv and argnodes:
            idx = [int(self.ev(env, a)) for a in argnodes]
            dims = self.addr_dims.get(pv)
            if dims and len(idx) < len(dims):
                # strdat(x): address of element (x,0,...)
                full = idx + [0] * (len(dims) - len(idx))
                return pv + self._arr_index(dims, full) * 4
            addr = pv + idx[0] * 4
            if 0 <= addr < len(self.mem) - 4:
                return int.from_bytes(self.mem[addr:addr + 4], 'little', signed=True)
        if name == 'DATAADDRESS':
            label = argnodes[0][1]
            idx = env.prog.cdata_order.index(label)
            return (idx + 1) * 0x100000
        if name in ('GOSUB', 'GOSUB$', 'GOSUB#'):
            label = argnodes[0][1]
            sub_args = [self.ev(env, a) for a in argnodes[1:]]
            label_pc = env.prog.labels.get(label)
            if label_pc is None:
                label_pc = getattr(env.prog, 'method_pcs', {})[label]
            saved, saved_vars = self._gosub_entry(env, label_pc, sub_args)
            try:
                self.run_range(env, label_pc, len(env.prog.stmts))
                result = 0
            except ReturnExc as r:
                result = r.value
            self._gosub_exit(env, saved, saved_vars)
            if name == 'GOSUB$' and isinstance(result, int):
                return self.read_cstr(result)
            if name == 'GOSUB#':
                return float(result)
            return result
        args = [self.ev(env, a) for a in argnodes]
        if name == 'TIMER':
            return getattr(self, 'timer_value', 0)
        if name == 'CORETIMER':
            return int((time.time() - self.start_time) * 1000000) & 0xFFFFFFFF
        if name == 'PLAYWAVE':
            mode = int(args[0]) if args else 0
            total = getattr(self.disp, '_wave_total', 0)
            pos = self.disp.wave_pos()
            if mode == 1: return pos
            if mode == 2: return total
            return total - pos
        if name == 'RND':
            return self.rng.randint(0, 32767)
        if name == 'KEYS':
            self.disp.poll_events()
            return self.disp.keys
        if name == 'HEX$':
            v = int(args[0]) & 0xFFFFFFFF
            n = int(args[1]) if len(args) > 1 else 0
            return format(v, 'X').rjust(n, '0')[-n:] if n else format(v, 'X')
        if name == 'DEC$':
            v = args[0]
            return fmt_value(v)
        if name == 'ARGS':
            n = int(args[0])
            if n == 0:
                return len(env.args)
            if 1 <= n <= len(env.args):
                v = env.args[n - 1]
                return self.alloc_string(v) if isinstance(v, str) else v
            return 0
        if name == 'ARGS#':
            n = int(args[0])
            if 1 <= n <= len(env.args):
                return float(env.args[n - 1])
            return 0.0
        if name == 'ARGS$':
            n = int(args[0])
            if 1 <= n <= len(env.args):
                v = env.args[n - 1]
                return self.read_cstr(v) if isinstance(v, int) else str(v)
            return ''
        if name in ('PEEK16','PEEK32'):
            a=int(args[0]); n=2 if name=='PEEK16' else 4
            return sum(self.mem[a+i]<<(8*i) for i in range(n) if 0<=a+i<len(self.mem))
        if name == 'PEEK':
            a = int(args[0])
            return self.mem[a] if 0 <= a < len(self.mem) else 0
        if name == 'POKE':
            a = int(args[0])
            if 0 <= a < len(self.mem):
                self.mem[a] = int(args[1]) & 255
            return 0
        if name == 'SGN':
            v = args[0]
            return (v > 0) - (v < 0)
        if name in ('STRCMP', 'STRNCMP'):
            def bs(v):
                if isinstance(v, int):
                    return self.read_cstr(v).encode('utf-8')
                return str(v).encode('utf-8')
            a, b = bs(args[0]), bs(args[1])
            if name == 'STRNCMP':
                n = int(args[2]); a, b = a[:n], b[:n]
            for i in range(max(len(a), len(b))):
                ca = a[i] if i < len(a) else 0
                cb = b[i] if i < len(b) else 0
                if ca != cb: return ca - cb
            return 0
        if name == 'VAL#':
            m = re.match(r'\s*[-+]?[\d.]+', str(args[0]))
            return float(m.group()) if m else 0.0
        if name == 'VAL':
            m = re.match(r'\s*[-+]?\d+', str(args[0]))
            return int(m.group()) if m else 0
        if name == 'SPRINTF$':
            fmt = str(args[0]) if args else ''
            val = float(args[1]) if len(args) > 1 else 0.0
            try:
                return fmt % val
            except Exception:
                return fmt
        if name in ('STRFTIME$', 'GETTIME$'):
            import datetime
            def parse_iso(s):
                try:
                    return datetime.datetime.fromisoformat(str(s))
                except Exception:
                    return datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None) + datetime.timedelta(seconds=self.clock_offset)
            if name == 'GETTIME$':
                base = parse_iso(args[0]) if args else datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None) + datetime.timedelta(seconds=self.clock_offset)
                if len(args) > 1:
                    base += datetime.timedelta(seconds=int(args[1]))
                return base.strftime('%Y-%m-%dT%H:%M:%S')
            fmt = str(args[0]) if args else ''
            base = parse_iso(args[1]) if len(args) > 1 else datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None) + datetime.timedelta(seconds=self.clock_offset)
            try:
                return base.strftime(fmt)
            except Exception:
                return fmt
        if name == 'SYSTEM':
            n = int(args[0])
            if n == 2:
                return self.alloc_string('KM-1514')
            if n == 4:
                return getattr(self, 'sys_clock_hz', 0)
            if n == 6:
                return 192
            if n == 5:
                return self.alloc_string('pico_ili9341.h' if self.disp.mode == 'P' else 'pico_ntsc.h')
            if n == 202:
                raise RebootExc()
            if n == 7:
                return 12
            if n == 30:
                return 0
            if n == 40:
                return 1
            if n == 55:
                return getattr(self, 'sys_baud_mmc', 10000000)
            if n == 56:
                return getattr(self, 'sys_baud_lcd', 0)
            if n in (250, 251):
                size = int(args[1]) if len(args) > 1 else 0
                addr = self.alloc(max(0, size))
                if n == 250 and size > 0:
                    self.mem[addr:addr + size] = b'\x00' * size
                return addr
            if n == 26:
                return self.disp.text_x
            if n == 27:
                return self.disp.text_y
            if n == 20:
                self.tvram_stride = self.disp.text_width
                return self.disp.text_width
            if n == 21:
                return self.disp.text_rows
            if n == 22:
                return W
            if n == 23:
                return H
            if n == 24:
                return self.disp.text_color
            if n == 25:
                return self.disp.gcolor
            if n == 28:
                return self.disp.point[0]
            if n == 29:
                return self.disp.point[1]
            return 0
        if name == 'READ$':
            v = self.current_prog.data_values[self.data_ptr] if self.data_ptr < len(self.current_prog.data_values) else ''
            self.data_ptr += 1
            return str(v)
        if name == 'CREAD':
            v = self.current_prog.data_values[self.data_ptr] if self.data_ptr < len(self.current_prog.data_values) else 0
            self.data_ptr += 1
            return int(v) & 255 if not isinstance(v, str) else 0
        if name == 'READ':
            v = self.current_prog.data_values[self.data_ptr] if self.data_ptr < len(self.current_prog.data_values) else 0
            self.data_ptr += 1
            return int(v) if not isinstance(v, str) else 0
        if name == 'TVRAM':
            addr = int(args[0])
            # TVRAMのアドレス計算幅: WIDTH/SYSTEM(20)を使わない
            # Type P用プログラムは30文字幅前提 (BLOCK.BAS等)
            y, x = divmod(addr, getattr(self, 'tvram_stride', 30))
            v = self.disp.tvram[y][x] if 0 <= y < len(self.disp.tvram) and 0 <= x < 64 else 32
            if os.environ.get('KMDEBUG'):
                with open('kmbasic-debug.log', 'a') as f:
                    f.write(f'TVRAM addr={addr} width={self.disp.text_width} x={x} y={y} v={v}\n')
            return v
        if name == 'GCOLOR':
            x, y = int(args[0]), int(args[1])
            if not (0 <= x < W and 0 <= y < H):
                return 0
            rgb = tuple(self.disp.img.get_at((x, y)))[:3]
            for i, c in enumerate(self.disp.pal):
                if c == rgb:
                    return i
            return 0
        if name == 'DRAWCOUNT':
            return self.stmt_count // 10 if os.environ.get('KMFAST') else int((time.time() - self.start_time) * 60) + getattr(self, 'drawcount_offset', 0)
        if name == 'SYSTEM$':
            n = int(args[0])
            if n == 0: return 'Phyllosoma' if self.disp.mode == 'P' else 'Puerulus'
            if n == 1: return '1.7.2'
            if n == 2: return 'KM-1514'
            return ''
        if name == 'GETDIR$':
            return getattr(self,'fs_cwd','/')
        if name == 'SETDIR':
            full, virt = self.fs_resolve(args[0])
            if os.path.isdir(full):
                self.fs_cwd = virt if virt=='/' else virt+'/'
                return 0
            return -1
        if name == 'FFIND$':
            import fnmatch, datetime as _dt
            if args:
                pat = str(args[0])
                base = self.fs_resolve(args[1])[0] if len(args)>1 else self.fs_resolve(getattr(self,'fs_cwd','/'))[0]
                try: entries = sorted(os.listdir(base))
                except OSError: entries=[]
                matched = [e for e in entries if fnmatch.fnmatch(e.upper(), pat.upper())]
                self.fs_find = []
                used = set()
                if not hasattr(self,'fs_alias'): self.fs_alias={}
                for e in matched:
                    alias = e.upper()
                    stem, dot, ext = e.rpartition('.')
                    if not dot: stem, ext = e, ''
                    if len(stem)>8 or len(ext)>3:
                        clean = ''.join(c if c.isalnum() or c in '-_' else '_' for c in stem.upper())
                        n=1
                        while True:
                            cand = clean[:8-1-len(str(n))] + '~' + str(n) + ('.'+ext.upper()[:3] if ext else '')
                            if cand not in used: break
                            n+=1
                        alias = cand
                    used.add(alias.upper())
                    self.fs_alias[alias.upper()] = e
                    self.fs_find.append((alias, os.path.join(base,e)))
                self.fs_find_i = 0
            if getattr(self,'fs_find_i',0) >= len(getattr(self,'fs_find',[])):
                self.fs_current = None
                return ''
            e, full = self.fs_find[self.fs_find_i]; self.fs_find_i += 1
            self.fs_current = full
            return e
        if name == 'FINFO':
            full = getattr(self,'fs_current',None)
            if not full: return 0
            try: st = os.stat(full)
            except OSError: return 0
            import datetime as _dt
            dt = _dt.datetime.fromtimestamp(st.st_mtime)
            x = int(args[0])
            if x==0: return 0 if os.path.isdir(full) else st.st_size
            if x==1: return ((dt.year-1980)<<9)|(dt.month<<5)|dt.day
            if x==2: return (dt.hour<<11)|(dt.minute<<5)|(dt.second//2)
            if x==3: return 0x10 if os.path.isdir(full) else 0x20
            return 0
        if name == 'FINFO$':
            full = getattr(self,'fs_current',None)
            if not full: return ''
            import datetime as _dt
            dt = _dt.datetime.fromtimestamp(os.stat(full).st_mtime)
            return dt.strftime('%Y-%m-%dT%H:%M:%S') if int(args[0])==0 else dt.strftime('%Y-%m-%d')
        if name == 'FOPEN':
            full, virt = self.fs_resolve(args[0])
            mode = str(args[1]) if len(args)>1 else 'r'
            handle = int(args[2]) if len(args)>2 else 1
            pymode = {'r':'rb','r+':'r+b','w':'wb','w+':'w+b','a':'ab','a+':'a+b'}.get(mode,'rb')
            try:
                f = open(full, pymode)
            except OSError:
                return 0
            if not hasattr(self,'fs_files'): self.fs_files={}
            if handle in self.fs_files:
                try: self.fs_files[handle].close()
                except Exception: pass
            self.fs_files[handle]=f; self.fs_active=handle
            return handle
        if name == 'FINPUT$':
            f = self.fs_file()
            if not f: return ''
            if args:
                data = f.read(int(args[0]))
                return data.decode('utf-8','replace')
            line = f.readline()
            return line.decode('utf-8','replace')
        if name == 'FEOF':
            f = self.fs_file()
            if not f: return 1
            pos = f.tell(); data = f.read(1)
            if not data: return 1
            f.seek(pos); return 0
        if name == 'FLEN':
            f = self.fs_file()
            if not f: return 0
            pos=f.tell(); f.seek(0,2); n=f.tell(); f.seek(pos); return n
        if name == 'FGETC':
            f = self.fs_file()
            if not f: return -1
            b = f.read(1)
            return b[0] if b else -1
        if name == 'FGET':
            f = self.fs_file()
            if not f: return 0
            addr = int(args[0]); n = int(args[1])
            data = f.read(n)
            self.mem[addr:addr+len(data)] = data
            return len(data)
        if name == 'FPUT':
            f = self.fs_file()
            if not f: return 0
            addr = int(args[0]); n = int(args[1])
            return f.write(bytes(self.mem[addr:addr+n]))
        if name == 'FPUTC':
            f = self.fs_file()
            if not f: return 0
            return f.write(bytes([int(args[0])&255]))
        if name == 'FREMOVE':
            full,_ = self.fs_resolve(args[0])
            try:
                if os.path.isdir(full): os.rmdir(full)
                else: os.remove(full)
                return 0
            except OSError: return -1
        if name == 'FRENAME':
            a,_ = self.fs_resolve(args[0]); b,_ = self.fs_resolve(args[1])
            try: os.rename(a,b); return 0
            except OSError: return -1
        if name == 'MKDIR':
            full,_ = self.fs_resolve(args[0])
            try: os.mkdir(full); return 0
            except OSError: return -1
        if name == 'READKEY':
            self.disp.refresh(force=True, always=True)
            self.disp.poll_events()
            q = getattr(self.disp,'key_queue',[])
            return q.pop(0) if q else 0
        if name == 'INPUT$':
            self.disp.refresh(force=True, always=True)
            buf=''
            while not self.disp.closed:
                self.disp.poll_events()
                q = getattr(self.disp,'key_queue',[])
                if q:
                    k = q.pop(0); asc = k & 255
                    if asc==27:
                        return ''
                    if asc==13:
                        self.disp.print_text('\n', newline=False); break
                    if asc==8:
                        if buf:
                            buf=buf[:-1]
                            self.disp.text_x=max(0,self.disp.text_x-1)
                            self.disp.print_text(' ', newline=False)
                            self.disp.text_x=max(0,self.disp.text_x-1)
                    elif asc>=32:
                        buf += chr(asc); self.disp.print_text(chr(asc), newline=False)
                    self.disp.refresh(force=True)
                else:
                    time.sleep(0.01)
            return buf
        if name == 'MUSIC': return self.disp.music_remaining()
        if name in ('PLAY', 'IN', 'ANALOG', 'I2CREAD', 'SPIREAD', 'I2CERROR'): return 0
        if name.endswith('#') and name[:-1] in ('SIN','COS','TAN','ASIN','ACOS','ATAN','SINH','COSH','TANH','EXP','LOG','LOG10','SQRT','CEIL','FLOOR','FABS'):
            import math
            fn = {'FABS': math.fabs}.get(name[:-1], getattr(math, name[:-1].lower(), None))
            try:
                return fn(float(args[0]))
            except (ValueError, OverflowError):
                return 0.0
        if name == 'ATAN2#':
            import math
            return math.atan2(float(args[0]), float(args[1]))
        if name == 'POW#':
            try:
                return float(args[0]) ** float(args[1])
            except (ValueError, OverflowError, ZeroDivisionError):
                return 0.0
        if name == 'FMOD#':
            import math
            return math.fmod(float(args[0]), float(args[1])) if float(args[1]) else 0.0
        if name == 'MODF#':
            import math
            return math.modf(float(args[0]))[0]
        if name == 'NOT#':
            return 1.0 if float(args[0]) == 0 else 0.0
        if name == 'RND#':
            return self.rng.random()
        if name == 'FLOAT#': return float(args[0])
        if name == 'INKEY':
            self.disp.poll_events()
            if args:
                vk = int(args[0])
                pg = self.disp.pg
                pressed = pg.key.get_pressed()
                keymap2 = {0x08:pg.K_BACKSPACE,0x09:pg.K_TAB,0x0D:pg.K_RETURN,
                           0x10:pg.K_LSHIFT,0x11:pg.K_LCTRL,0x12:pg.K_LALT,
                           0x1B:pg.K_ESCAPE,0x20:pg.K_SPACE,
                           0x21:pg.K_PAGEUP,0x22:pg.K_PAGEDOWN,0x23:pg.K_END,
                           0x24:pg.K_HOME,0x25:pg.K_LEFT,0x26:pg.K_UP,
                           0x27:pg.K_RIGHT,0x28:pg.K_DOWN,0x2D:pg.K_INSERT,
                           0x2E:pg.K_DELETE,0xA0:pg.K_LSHIFT,0xA1:pg.K_RSHIFT,
                           0xA2:pg.K_LCTRL,0xA3:pg.K_RCTRL,0xA4:pg.K_LALT,
                           0xA5:pg.K_RALT}
                for n in range(1,13): keymap2[0x6F+n] = getattr(pg,'K_F%d'%n)
                k = keymap2.get(vk)
                if k is not None: return 1 if pressed[k] else 0
                if 65<=vk<=90: return 1 if pressed[getattr(pg,'K_'+chr(vk).lower())] else 0
                if 48<=vk<=57: return 1 if pressed[getattr(pg,'K_'+chr(vk))] else 0
                return 0
            q = getattr(self.disp,'key_queue',[])
            return (q[0]>>8)&255 if q else 0
        if name == 'ABS': return abs(args[0])
        if name == 'INT': return int(args[0])
        if name == 'LEN': return len(str(args[0]))
        if name == 'CHR$': return chr(int(args[0]))
        if name == 'ASC': return ord(str(args[0])[0]) if str(args[0]) else 0
        if name == 'NEW':
            raise RuntimeError('NEW needs class name')
        if name == 'DNS$':
            try:
                return socket.gethostbyname(str(args[0]))
            except OSError:
                self.wifierr = 2
                return ''
        if name == 'IFCONFIG$':
            x = int(args[0])
            try:
                s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                s.connect(('8.8.8.8', 80))
                ip = s.getsockname()[0]
                s.close()
            except OSError:
                ip = '0.0.0.0'
            if x == 0:
                return ip
            if x == 1:
                return '255.255.255.0'
            if x == 2:
                return ip.rsplit('.', 1)[0] + '.1'
            if x == 3:
                return ip.rsplit('.', 1)[0] + '.1'
            if x == 16:
                import uuid
                mac = uuid.getnode()
                return ':'.join('%02x' % ((mac >> (8 * i)) & 255) for i in range(5, -1, -1))
            return ''
        if name == 'TCPACCEPT':
            return self.net_accept()
        if name == 'TCPSERVER':
            return self.net_server(int(args[0]) if args else 80, int(args[1]) if len(args) > 1 else 1)
        if name == 'TCPSTATUS':
            x = int(args[0])
            if len(args) > 1:
                # サーバー使用時: 第2引数はコネクションID (wifi.txt)
                self.net_accept_poll()
                c = getattr(self, 'conns', {}).get(int(args[1]))
                if not c:
                    return 0
                if x == 0:
                    return 0 if c[2] else 1
                if x == 1:
                    return len(c[1])
                return 0
            self.net_poll()
            if x == 0:
                return 1 if (self.sock is not None and not self.sock_eof) else 0
            if x == 1:
                return len(self.recv_buf)
            return 0
        if name == 'WIFIERR':
            return self.wifierr
        if name == 'WIFIERR$':
            return {0: 'No error', 1: 'Disconnected', 2: 'DNS error',
                    3: 'Connection timeout', 4: 'WiFi not connected'}.get(self.wifierr, 'Error %d' % self.wifierr)
        if name == 'TCPCLIENT':
            return self.net_connect(str(args[0]), int(args[1]) if len(args) > 1 else 80)
        if name == 'TLSCLIENT':
            port = int(args[1]) if len(args) > 1 else 443
            verify = bool(int(args[2])) if len(args) > 2 else False
            return self.net_connect(str(args[0]), port, tls=True, verify=verify)
        if name == 'TCPSEND':
            if len(args) > 2:
                self.net_accept_poll()
                c = getattr(self, 'conns', {}).get(int(args[2]))
                if not c: return 1
                try: c[0].sendall(self._send_bytes(args)); return 0
                except OSError: return 1
            return self.net_send(self._send_bytes(args))
        if name == 'TCPRECEIVE':
            if len(args) > 2:
                self.net_accept_poll()
                c = getattr(self, 'conns', {}).get(int(args[2]))
                if not c: return 0
                n = min(int(args[1]), len(c[1]))
                if n > 0:
                    self.mem[int(args[0]):int(args[0])+n] = bytes(c[1][:n])
                    del c[1][:n]
                return n
            return self.net_receive(int(args[0]), int(args[1]))
        if name == 'TCPCLOSE':
            if args:
                # コネクションID指定時はその接続だけを切る (wifi.txt)
                c = getattr(self, 'conns', {}).pop(int(args[0]), None)
                if c:
                    try: c[0].close()
                    except Exception: pass
                return 0
            if getattr(self, 'listen_sock', None):
                self.net_close_server()
                return 0
            return self.net_close()
        if name == 'NTP':
            return self.net_ntp()
        raise RuntimeError(f'unknown function {name}')

    def arr_get(self, arr, idx):
        dims, data = arr
        pos = self._arr_index(dims, idx)
        if isinstance(data, tuple):
            addr = data[1] + pos * 4
            if data[0] == 'fheap':
                import struct
                return struct.unpack('<f', bytes(self.mem[addr:addr + 4]))[0]
            return int.from_bytes(self.mem[addr:addr + 4], 'little', signed=True)
        return data[pos]
    def arr_set(self, arr, idx, value):
        dims, data = arr
        pos = self._arr_index(dims, idx)
        if isinstance(data, tuple):
            addr = data[1] + pos * 4
            if data[0] == 'fheap':
                import struct
                self.mem[addr:addr + 4] = struct.pack('<f', float(value))
            else:
                self.mem[addr:addr + 4] = int(value).to_bytes(4, 'little', signed=True)
        else:
            data[pos] = value
    def _arr_index(self, dims, idx):
        pos = 0
        for d, i in zip(dims, idx):
            i = max(0, min(i, d - 1))
            pos = pos * d + i
        return pos

    # ----- classes -----
    def load_class(self, prog, name):
        if name.startswith('CKNJ') or name == 'HTTPD':
            self.classes[name] = 'builtin'
            return
        here = os.path.dirname(os.path.abspath(__file__))
        candidates = [
            os.path.join(prog.dir, name + '.BAS'),
            os.path.join(prog.dir, 'LIB', name, name + '.BAS'),
            os.path.join(prog.dir, name.lower() + '.bas'),
            os.path.join(here, 'LIB', name, name + '.BAS'),
            # クラスファイル (LIB/STRDIM/STRDIM.BAS) からの依存解決: LIB/MA/MA.BAS
            os.path.join(os.path.dirname(prog.dir), name, name + '.BAS'),
            os.path.join(os.getcwd(), 'LIB', name, name + '.BAS'),
        ]
        for path in candidates:
            if os.path.exists(path):
                cdef = ClassDef(path)
                self.classes[name] = cdef
                for text, _ in cdef.prog.stmts:
                    m = re.match(r'USECLASS\s+(.+)', text, re.I)
                    if m:
                        for cn in m.group(1).split(','):
                            cn = cn.strip().upper()
                            if cn and cn not in self.classes:
                                self.load_class(cdef.prog, cn)
                return
        raise RuntimeError(f'class file not found: {name}')

    def new_instance(self, env, classname, args):
        if classname == 'HTTPD':
            port = int(args[0]) if args else 80
            root = str(args[1]) if len(args) > 1 else '/'
            self.net_server(port, 1)
            return ('obj', classname, {'_port': port, '_root': root, '_uri': '', '_params': {}})
        if classname.startswith('CKNJ'):
            size = int(classname[4:]) if classname[4:].isdigit() else 12
            return ('obj', classname, {'_size': size, '_enc': args[0] if args else 'EUC-JP'})
        cdef = self.classes.get(classname)
        if cdef is None or cdef == 'builtin':
            raise RuntimeError(f'class not loaded: {classname}')
        fields = dict(cdef.fields)
        obj = ('obj', classname, fields)
        if 'INIT' in cdef.methods:
            self.run_method(env, cdef, 'INIT', obj, args)
        return obj

    def call_method(self, env, obj, method, args):
        if not (isinstance(obj, tuple) and obj[0] == 'obj'):
            raise RuntimeError(f'method call on non-object: {method}')
        classname, fields = obj[1], obj[2]
        if classname == 'HTTPD':
            return self.httpd_method(fields, method, args)
        if classname.startswith('CKNJ'):
            return self.cknj_method(fields, method, args)
        cdef = self.classes[classname]
        lookup = method[:-1] if method[-1:] in ('$', '#') and method not in cdef.methods else method
        result = self.run_method(env, cdef, lookup, obj, args)
        if method.endswith('$') and isinstance(result, int):
            return self.read_cstr(result)
        return result

    def call_static(self, env, classname, method, args):
        cdef = self.classes.get(classname)
        if cdef is None or cdef == 'builtin':
            raise RuntimeError(f'static call on unknown class {classname}')
        return self.run_method(env, cdef, method, None, args)

    def run_method(self, env, cdef, method, obj, args):
        if method not in cdef.methods and method[-1:] in ('$', '#'):
            method = method[:-1]
        start, end = cdef.methods[method]
        menv = Env(self, cdef.prog,
                   instance=(obj[1], obj[2]) if obj else None, args=args)
        # static fields visible
        for (cn, fn), v in list(self.statics.items()):
            if cn == cdef.name:
                menv.vars[fn] = v
        try:
            self.run_range(menv, start, len(cdef.prog.stmts))
            result = 0
        except ReturnExc as r:
            result = r.value
        for fn in cdef.static_names:
            for key in (fn, fn + '$'):
                if key in menv.vars:
                    self.statics[(cdef.name, key)] = menv.vars[key]
        return result

    def httpd_method(self, fields, method, args):
        if method in ('START', 'START$'):
            # 公式例 (wifi.txt) は u$=h.START$() でURIを受け取る。
            # HDEAMON.BAS は h.START() + h.LASTURI$() の形。
            if not getattr(self, 'listen_sock', None):
                raise RuntimeError(
                    'HTTPD: port %s を開けませんでした '
                    '(使用中か、権限/ファイアウォールの許可が必要です)'
                    % fields.get('_port', 80))
            # 接続を1件処理するまで待つ
            while not self.disp.closed:
                cid = self.net_accept()
                if cid:
                    c = self.conns.get(cid)
                    if not c:
                        continue
                    deadline = time.time() + 2
                    while b'\r\n\r\n' not in bytes(c[1]) and time.time() < deadline and not c[2]:
                        time.sleep(0.01); self.net_accept_poll()
                    req = bytes(c[1]).decode('utf-8', 'replace')
                    c[1] = bytearray()
                    uri = '/'
                    m = re.match(r'GET\s+(\S+)', req)
                    if m: uri = m.group(1)
                    fields['_uri'] = uri
                    path, _, query = uri.partition('?')
                    params = {}
                    for pair in query.split('&'):
                        if '=' in pair:
                            k, v = pair.split('=', 1); params[k] = v
                    fields['_params'] = params
                    if path in ('/', ''):
                        path = '/index.htm'
                    full, _v = self.fs_resolve(fields['_root'].rstrip('/') + path)
                    try:
                        with open(full, 'rb') as f:
                            body = f.read()
                        status = '200 OK'
                    except OSError:
                        body = b'404 Not Found'; status = '404 Not Found'
                    ctype = 'text/html' if path.endswith(('.htm', '.html')) else 'application/octet-stream'
                    resp = (f'HTTP/1.0 {status}\r\nContent-Type: {ctype}\r\n'
                            f'Content-Length: {len(body)}\r\nConnection: close\r\n\r\n').encode() + body
                    try: c[0].sendall(resp)
                    except OSError: pass
                    try: c[0].close()
                    except Exception: pass
                    self.conns.pop(cid, None)
                    return uri if method == 'START$' else 0
                self.disp.pump(0.01)
            return '' if method == 'START$' else 0
        if method in ('LASTURI$', 'LASTURI'):
            return fields.get('_uri', '')
        if method in ('GETPARAM$', 'GETPARAM'):
            return fields.get('_params', {}).get(str(args[0]), '') if args else ''
        return 0

    def cknj_method(self, fields, method, args):
        if method == 'GPRT':
            s = str(args[0])
            fg = int(args[1]) if len(args) > 1 else 7
            bg = (int(args[2]) if len(args) > 2 else -1) & 255  # 実機: PLT=fg*256+bg, -1は255(白)
            size = fields.get('_size', 12)
            x, y = self.disp.point
            # CKNJ8は半角も全角幅、CKNJ12/16は半角幅
            self.disp.text(x, y, s, fg, bg, size=size,
                           char_w=size if size == 8 else None)
            return 0
        return 0

    # ----- statement execution -----
    def run(self, prog):
        prog.validate_declarations()
        self.prog_dir = getattr(prog, 'dir', None)
        # OPTION CLASSCODE: 以降をクラス定義として登録し、前半を実行
        for idx, (text, _ln) in enumerate(prog.stmts):
            if re.match(r'OPTION\s+CLASSCODE\b', text.upper()):
                import copy
                class_prog = copy.copy(prog)
                class_prog.stmts = prog.stmts[idx+1:]
                class_prog.labels = {}
                for i2, (t2, _l2) in enumerate(class_prog.stmts):
                    m2 = re.match(r'LABEL\s+(\w+)', t2.upper())
                    if m2: class_prog.labels[m2.group(1)] = i2
                cname = os.path.splitext(os.path.basename(prog.path))[0].upper()
                self.classes[cname] = ClassDef(prog.path, prog=class_prog, name=cname)
                prog.stmts = prog.stmts[:idx]
                break
        self.current_prog = prog
        self.main_dir = prog.dir
        env = Env(self, prog)
        # DIMはコンパイル時に確保されるため、定数サイズのDIMを先に確保
        for text, _ in prog.stmts:
            m = re.match(r'DIM\s+(.+)', text, re.I)
            if m:
                for part in re.findall(r'([A-Za-z_]\w*[#$]?)\(([0-9,]+)\)', m.group(1)):
                    name = part[0].upper()
                    dims = [int(v) + 1 for v in part[1].split(',')]
                    size = 1
                    for d in dims:
                        size *= d
                    if name not in env.arrays:
                        env.arrays[name] = (dims, ('fheap' if name.endswith('#') else 'heap', self.alloc(size * 4)))
        try:
            self.run_range(env, 0, len(prog.stmts))
        except EndExc:
            pass

    def _gosub_entry(self, env, label_pc, sub_args):
        # VAR宣言のあるサブルーチンはローカル変数を退避する
        saved_vars = {}
        prog = env.prog
        cache = getattr(prog, '_var_cache', None)
        if cache is None:
            cache = prog._var_cache = {}
        names = cache.get(label_pc)
        if names is None:
            names = []
            idx = label_pc
            while idx < len(prog.stmts):
                text = prog.stmts[idx][0].strip()
                if text.upper().startswith('VAR '):
                    names += [n.strip().upper() for n in text[4:].split(',') if n.strip()]
                elif names:
                    break
                idx += 1
                if idx > label_pc + 10:
                    break
            cache[label_pc] = names
        for name in names:
            base = name[:-1] if name[-1:] in ('$', '#') else name
            for form in (base, base + '#', base + '$'):
                saved_vars[form] = env.vars.get(form, None)
        saved_args = env.args
        env.args = sub_args
        return saved_args, saved_vars

    def _gosub_exit(self, env, saved_args, saved_vars):
        env.args = saved_args
        for name, v in saved_vars.items():
            if v is None:
                env.vars.pop(name, None)
            else:
                env.vars[name] = v

    def check_interrupts(self, env):
        ints = getattr(self, 'interrupts', None)
        if not ints or getattr(self, '_in_isr', False):
            return
        now = time.time()
        fire = []
        for kind, (label, args) in list(ints.items()):
            if kind == 'TIMER':
                period = getattr(self, 'timer_period', 0)
                if period and now >= getattr(self, '_timer_next', 0):
                    self._timer_next = now + period
                    self.timer_value = getattr(self, 'timer_value', 0) + 1
                    fire.append((label, args))
            elif kind == 'DRAWCOUNT':
                if now >= getattr(self, '_dc_next', 0):
                    self._dc_next = now + 1/60
                    fire.append((label, args))
            elif kind == 'KEYS':
                self.disp.poll_events()
                if self.disp.keys != getattr(self, '_keys_prev', 0):
                    self._keys_prev = self.disp.keys
                    fire.append((label, args))
            elif kind == 'INKEY':
                self.disp.poll_events()
                if getattr(self.disp, 'key_queue', None):
                    fire.append((label, args))
            elif kind == 'WAVE':
                total = getattr(self.disp, '_wave_total', 0)
                if total and self.disp.wave_pos() >= total and not getattr(self, '_wave_fired', False):
                    self._wave_fired = True
                    fire.append((label, args))
            elif kind == 'CORETIMER':
                if getattr(self, 'coretimer_target', None) is not None and int((now - self.start_time) * 1000000) >= self.coretimer_target:
                    self.coretimer_target = None
                    fire.append((label, args))
        for label, args in fire:
            self._in_isr = True
            try:
                saved_args, saved_vars = self._gosub_entry(env, env.prog.labels[label], args)
                try:
                    self.run_range(env, env.prog.labels[label], len(env.prog.stmts))
                except ReturnExc:
                    pass
                self._gosub_exit(env, saved_args, saved_vars)
            finally:
                self._in_isr = False

    def run_range(self, env, start, end):
        prog = env.prog
        pc = start
        gosub_stack = []
        for_stack = []   # [varname, endval, step, pc_of_for]
        while pc < end:
            if self.disp.closed:
                raise EndExc()
            text, lineno = prog.stmts[pc]
            self.stmt_count += 1
            if _KMTRACE: print('TRACE', lineno, text)
            if self.stmt_count % 2000 == 0:
                now = time.time()
                if now - getattr(self, '_last_pump', 0) >= 0.1:
                    self._last_pump = now
                    self.disp.pump(0)
                if self.disp.headless and self.stmt_count > int(os.environ.get('KMMAXSTMT','30000000')):
                    raise EndExc()
            self.check_interrupts(env)
            try:
                pc = self.exec_stmt(env, pc, gosub_stack, for_stack)
            except ReturnExc:
                # 1行IFの残り文にRETURNがある場合、そのReturnExcも
                # ここで受けて次の戻り先へ進む
                while True:
                    if not gosub_stack:
                        raise
                    pc, saved_args, saved_vars = gosub_stack.pop()
                    self._gosub_exit(env, saved_args, saved_vars)
                    if isinstance(pc, tuple) and pc[0] == 'cont':
                        try:
                            pc = self._exec_subs(env, pc[2], pc[1], gosub_stack, for_stack)
                        except ReturnExc:
                            continue
                    break
            except (EndExc, RebootExc):
                raise
            except Exception as e:
                raise RuntimeError(f'line {lineno}: {text} -> {e}')

    def exec_sound(self, env, toks):
        if len(toks) < 2 or toks[1][0] != 'name':
            return
        idx = env.prog.data_label_index.get(toks[1][1])
        if idx is None:
            return
        items = []
        repeat = 1
        for v in env.prog.data_values[idx:idx + 33]:
            if not isinstance(v, int):
                break
            if v <= 0xFFFF:
                repeat = v
                break
            items.append(v)
        self.disp.play_sound(items, repeat)

    def exec_graphics(self, env, toks, kw):
        # BOXFILL/LINE/CIRCLE/CIRCLEFILL: [x1,y1],x2,y2[,c] 省略時は現在位置/GCOLOR
        if toks[1] == ('op', ','):
            vals, _ = parse_expr_list(toks, 2)
            v = [int(self.ev(env, x)) for x in vals]
            x1, y1 = self.disp.point
            rest = v
        else:
            vals, _ = parse_expr_list(toks, 1)
            v = [int(self.ev(env, x)) for x in vals]
            x1, y1 = v[0], v[1]
            rest = v[2:]
        if kw in ('CIRCLE', 'CIRCLEFILL'):
            r = rest[0]
            c = rest[1] if len(rest) > 1 else self.disp.gcolor
            self.disp.circle(x1, y1, r, c, kw == 'CIRCLEFILL')
        else:
            x2, y2 = rest[0], rest[1]
            c = rest[2] if len(rest) > 2 else self.disp.gcolor
            if kw == 'BOXFILL':
                self.disp.boxfill(x1, y1, x2, y2, c)
            else:
                self.disp.line(x1, y1, x2, y2, c)
            self.disp.point = (x2, y2)

    def exec_drawcount(self, env, toks):
        # DRAWCOUNT x: 現在のカウントをxに設定。0の場合はフレーム境界として扱う
        val = 0
        if len(toks) > 2:
            p = ExprParser(toks, 1)
            val = int(self.ev(env, p.parse()))
        now = time.time()
        if val == 0:
            last = getattr(self, '_last_drawcount_reset', 0)
            if last and now - last < 1 / 60 and not os.environ.get('KMFAST'):
                self.disp.pump(1 / 60 - (now - last))
                now = time.time()
            self._last_drawcount_reset = now
            self.start_time = now
            self.drawcount_offset = 0
            if getattr(self.disp, '_dirty', False):
                self.disp.refresh(force=True)
        else:
            self.drawcount_offset = val - int((now - self.start_time) * 60)

    def _validate_stmt_args(self, toks):
        # 実機コンパイラは文の後に空白・行末・':'以外があるとSyntax error
        # (compiler.c compile_line)。引数個数が固定の文は余分なトークンを弾く。
        if not toks or toks[0][0] != 'name':
            return
        # 1行IF経由ではendトークンが二重に付くことがある
        toks = list(toks)
        while len(toks) > 1 and toks[-1][0] == 'end' and toks[-2][0] == 'end':
            toks.pop()
        kw = toks[0][1]
        noarg = ('CLS', 'GCLS', 'END', 'BREAK', 'CONTINUE', 'ENDIF', 'ELSE',
                 'WEND', 'IDLE', 'NTP', 'NEXT')
        if kw in noarg:
            if len(toks) > 2:
                raise SyntaxError(f'{kw} takes no argument')
            return
        if kw in ('GOTO', 'RESTORE', 'LABEL'):
            if len(toks) > 3:
                raise SyntaxError(f'syntax error: extra token after {kw}')
            return
        fixed = {'WAIT': (1, 1), 'COLOR': (1, 1), 'GCOLOR': (1, 1),
                 'DELAYMS': (1, 1), 'DELAYUS': (1, 1), 'FILE': (1, 1),
                 'FSEEK': (1, 1), 'SETDIR': (1, 1), 'FREMOVE': (1, 1),
                 'MKDIR': (1, 1), 'USETIMER': (1, 1), 'TIMER': (1, 1),
                 'CORETIMER': (1, 1), 'DRAWCOUNT': (1, 1),
                 'WIDTH': (1, 2), 'FCLOSE': (0, 1), 'USEGRAPHIC': (0, 2),
                 'MUSIC': (1, 2), 'PLAYWAVE': (1, 2),
                 'CURSOR': (2, 2), 'POINT': (2, 2), 'POKE': (2, 2),
                 'POKE16': (2, 2), 'POKE32': (2, 2), 'FPUT': (2, 2),
                 'FGET': (2, 2), 'FRENAME': (2, 2), 'SCROLL': (2, 2),
                 'BGCOLOR': (3, 3), 'GPALETTE': (4, 4), 'PALETTE': (4, 4)}
        if kw not in fixed:
            return
        lo, hi = fixed[kw]
        if len(toks) <= 2:
            if lo > 0:
                raise SyntaxError(f'{kw} requires an argument')
            return
        vals, pos = parse_expr_list(toks, 1)
        if not lo <= len(vals) <= hi or toks[pos][0] != 'end':
            raise SyntaxError(f'syntax error: extra token after {kw}')

    def exec_stmt(self, env, pc, gosub_stack, for_stack, toks_override=None):
        prog = env.prog
        text, lineno = prog.stmts[pc]
        if text[:3].upper() == 'REM' and (len(text) == 3 or not text[3].isalnum()):
            return pc + 1
        if toks_override is not None:
            toks = toks_override
        else:
            toks = prog._ast_cache.get(text)
            if toks is None:
                toks = tokenize(text)
                prog._ast_cache[text] = toks
        self._validate_stmt_args(toks)
        first = toks[0]

        if first[0] == 'name':
            kw = first[1]
            if kw == 'SOUND':
                self.exec_sound(env, toks)
                return pc + 1
            if kw == 'MUSIC':
                vals, _ = parse_expr_list(toks, 1)
                if vals:
                    self.disp.play_music(str(self.ev(env, vals[0])))
                return pc + 1
            if kw in ('REM', 'LABEL', 'USEVAR', 'OPTION', 'DELETE', 'PLAY'):
                return pc + 1
            if kw == 'WIDTH':
                p = ExprParser(toks, 1)
                self.disp.text_width = int(self.ev(env, p.parse()))
                self.tvram_stride = self.disp.text_width
                if os.environ.get('KMDEBUG'):
                    with open('kmbasic-debug.log', 'a') as f:
                        f.write(f'WIDTH -> {self.disp.text_width}\n')
                return pc + 1
            if kw == 'RESTORE':
                self.data_ptr = env.prog.data_label_index.get(toks[1][1], 0)
                return pc + 1
            if kw == 'USEPCG':
                return pc + 1
            if kw == 'PCG':
                vals, _ = parse_expr_list(toks, 1)
                code = int(self.ev(env, vals[0]))
                rows = []
                for v in vals[1:3]:
                    d = int(self.ev(env, v)) & 0xFFFFFFFF
                    rows += [(d >> 24) & 255, (d >> 16) & 255, (d >> 8) & 255, d & 255]
                self.disp.pcg[code] = tuple(rows[:8])
                return pc + 1
            if kw == 'DATA':
                return pc + 1
            if kw == 'DRAWCOUNT':
                self.exec_drawcount(env, toks)
                return pc + 1
            if kw == 'COLOR':
                p = ExprParser(toks, 1)
                self.disp.text_color = int(self.ev(env, p.parse()))
                return pc + 1
            if kw == 'BGCOLOR':
                vals, _ = parse_expr_list(toks, 1)
                r, g, b = [int(self.ev(env, v)) & 255 for v in vals[:3]]
                self.disp.bgcolor = (r, g, b)
                if not self.disp.graphic_mode:
                    # テキストモード: 画面全体の背景色 (実機確認済み)
                    self.disp.img.fill((r, g, b))
                    # 既存テキストを再描画
                    for yy in range(self.disp.text_rows):
                        for xx in range(self.disp.text_width):
                            code = self.disp.tvram[yy][xx]
                            if code != 32:
                                self.disp.img.blit(self.disp.glyph(chr(code), self.disp.text_color, (r, g, b)), (xx * 8, yy * 8))
                    self.disp.refresh()
                return pc + 1
            if kw == 'SCROLL':
                vals, _ = parse_expr_list(toks, 1)
                dx, dy = [int(self.ev(env, v)) for v in vals[:2]]
                # テキストVRAMだけを文字単位で相対移動 (実機確認済み)
                old = self.disp.tvram
                new = [[32] * 64 for _ in range(30)]
                for yy in range(30):
                    for xx in range(64):
                        nx, ny = xx + dx, yy + dy
                        if 0 <= nx < 64 and 0 <= ny < 30:
                            new[ny][nx] = old[yy][xx]
                self.disp.tvram = new
                # テキスト領域を再描画 (グラフィックはそのままが理想だが
                # 単一画面のためテキスト行だけ描き直す)
                for yy in range(self.disp.text_rows):
                    for xx in range(self.disp.text_width):
                        code = new[yy][xx]
                        if code == 32 and old[yy][xx] == 32:
                            continue
                        self.disp._rect(xx * 8, yy * 8, xx * 8 + 7, yy * 8 + 7, self.disp.color(8))
                        if code != 32:
                            self.disp.img.blit(self.disp.glyph(chr(code), self.disp.text_color), (xx * 8, yy * 8))
                self.disp.refresh()
                return pc + 1
            if kw == 'CLS':
                self.disp.tvram = [[32] * 64 for _ in range(30)]
                if self.disp.graphic_mode:
                    self.disp.gcls(8)
                else:
                    self.disp.img.fill(self.disp.bgcolor)
                self.disp.text_x = 0
                self.disp.text_y = 0
                self.disp.refresh()
                return pc + 1
            if kw == 'FOPEN':
                vals, _ = parse_expr_list(toks, 1)
                self.call_func(env, 'FOPEN', vals)
                return pc + 1
            if kw == 'FCLOSE':
                vals, _ = parse_expr_list(toks, 1) if len(toks) > 2 else ([], 1)
                handle = int(self.ev(env, vals[0])) if vals else getattr(self,'fs_active',1)
                f = getattr(self,'fs_files',{}).pop(handle, None)
                if f: f.close()
                return pc + 1
            if kw == 'FILE':
                vals, _ = parse_expr_list(toks, 1)
                self.fs_active = int(self.ev(env, vals[0]))
                return pc + 1
            if kw in ('FREMOVE','MKDIR','FRENAME'):
                vals, _ = parse_expr_list(toks, 1)
                if kw == 'FRENAME':
                    a,_ = self.fs_resolve(self.ev(env, vals[0])); b,_ = self.fs_resolve(self.ev(env, vals[1]))
                    try: os.rename(a,b)
                    except OSError: pass
                else:
                    full,_ = self.fs_resolve(self.ev(env, vals[0]))
                    try:
                        if kw == 'MKDIR': os.mkdir(full)
                        elif os.path.isdir(full): os.rmdir(full)
                        else: os.remove(full)
                    except OSError: pass
                return pc + 1
            if kw == 'SETDIR':
                vals, _ = parse_expr_list(toks, 1)
                full, virt = self.fs_resolve(self.ev(env, vals[0]))
                if os.path.isdir(full):
                    self.fs_cwd = virt if virt=='/' else virt+'/'
                return pc + 1
            if kw in ('FPUT','FGET'):
                vals, _ = parse_expr_list(toks, 1)
                f = self.fs_file()
                if f:
                    addr = int(self.ev(env, vals[0])); n = int(self.ev(env, vals[1]))
                    if kw == 'FPUT':
                        f.write(bytes(self.mem[addr:addr+n]))
                    else:
                        data = f.read(n)
                        self.mem[addr:addr+len(data)] = data
                return pc + 1
            if kw == 'FSEEK':
                vals, _ = parse_expr_list(toks, 1)
                f = self.fs_file()
                if f: f.seek(int(self.ev(env, vals[0])))
                return pc + 1
            if kw == 'FPRINT':
                f = self.fs_file()
                if f:
                    rest = text.strip()[6:].strip()
                    out = ''
                    if rest:
                        vals, _ = parse_expr_list(toks, 1)
                        seps = [t[1] for t in toks if t[0] == 'op' and t[1] in (',',';')]
                        for i, v in enumerate(vals):
                            out += str(self.ev(env, v))
                            if i < len(seps) and seps[i] == ',':
                                out += ' ' * (16 - len(out) % 16)
                        if not rest.endswith(';') and not rest.endswith(','):
                            out += '\r\n'
                    else:
                        out = '\r\n'
                    f.write(out.encode('utf-8'))
                return pc + 1
            if kw == 'CURSOR':
                vals, _ = parse_expr_list(toks, 1)
                self.disp.text_x = int(self.ev(env, vals[0]))
                self.disp.text_y = int(self.ev(env, vals[1]))
                return pc + 1
            if kw in ('POKE','POKE16','POKE32'):
                vals, _ = parse_expr_list(toks, 1)
                a = int(self.ev(env, vals[0])); v = int(self.ev(env, vals[1]))
                n = {'POKE':1,'POKE16':2,'POKE32':4}[kw]
                for i in range(n):
                    if 0 <= a+i < len(self.mem):
                        self.mem[a+i] = (v >> (8*i)) & 255
                return pc + 1
            if kw == 'USECLASS':
                for t in toks[1:]:
                    if t[0] == 'name':
                        self.load_class(prog, t[1])
                return pc + 1
            if kw in ('DO', 'WHILE'):
                return self.exec_do(env, toks, pc, for_stack)
            if kw in ('LOOP', 'WEND'):
                return self.exec_loop_end(env, toks, pc, for_stack)
            if kw == 'BREAK':
                if for_stack:
                    frame = for_stack.pop()
                    return frame['brk']
                return pc + 1
            if kw == 'CONTINUE':
                if for_stack:
                    return for_stack[-1]['cont']
                return pc + 1
            if kw == 'USETIMER':
                vals, _ = parse_expr_list(toks, 1)
                us = int(self.ev(env, vals[0])) if vals else 0
                self.timer_period = us / 1000000 if us else 0
                self._timer_next = time.time() + self.timer_period
                return pc + 1
            if kw == 'TIMER':
                vals, _ = parse_expr_list(toks, 1)
                self.timer_value = int(self.ev(env, vals[0])) if vals else 0
                return pc + 1
            if kw == 'CORETIMER':
                vals, _ = parse_expr_list(toks, 1)
                self.coretimer_target = int(self.ev(env, vals[0])) if vals else None
                return pc + 1
            if kw == 'INTERRUPT':
                if not hasattr(self, 'interrupts'): self.interrupts = {}
                if len(toks) > 2 and toks[1] == ('name', 'STOP'):
                    self.interrupts.pop(toks[2][1], None)
                    return pc + 1
                kind = toks[1][1]
                label = toks[3][1] if len(toks) > 3 else ''
                args = []
                if len(toks) > 5:
                    vals, _ = parse_expr_list(toks, 5)
                    args = [self.ev(env, v) for v in vals]
                self.interrupts[kind] = (label, args)
                if kind == 'TIMER':
                    self._timer_next = time.time() + getattr(self, 'timer_period', 0)
                if kind == 'DRAWCOUNT':
                    self._dc_next = time.time() + 1/60
                if kind == 'WAVE':
                    self._wave_fired = False
                return pc + 1
            if kw == 'PLAYWAVE':
                vals, _ = parse_expr_list(toks, 1)
                path = str(self.ev(env, vals[0])) if vals else ''
                start = int(self.ev(env, vals[1])) if len(vals) > 1 else 0
                full, _v = self.fs_resolve(path) if path else ('', '')
                self.disp.play_wave(full if path else '', start)
                return pc + 1
            if kw in ('DELAYMS', 'DELAYUS'):
                vals, _ = parse_expr_list(toks, 1)
                v = int(self.ev(env, vals[0])) if vals else 0
                if not os.environ.get('KMFAST'):
                    self.disp.refresh(force=True)
                    self.disp.pump(v/1000 if kw == 'DELAYMS' else v/1000000)
                return pc + 1
            if kw == 'USEGRAPHIC':
                self.disp.graphic_mode = True
                # 実機ではUSEGRAPHICでテキスト画面がクリアされる
                self.disp.tvram = [[32] * 64 for _ in range(30)]
                self.disp.text_x = 0
                self.disp.text_y = 0
                return pc + 1
            if kw == 'SYSTEM':
                self.system_statement(env, toks)
                return pc + 1
            if kw in ('OUT', 'OUT8H', 'OUT8L', 'OUT16', 'PWM', 'I2C', 'I2CWRITE', 'I2CWRITEDATA', 'I2CREADDATA', 'SPI', 'SPIWRITE', 'SPIWRITEDATA', 'SPIREADDATA', 'SPISWAPDATA', 'USEPCG'):
                return pc + 1
            if kw == 'END':
                raise EndExc()
            if kw == 'RETURN':
                if len(toks) > 2:
                    p = ExprParser(toks, 1)
                    raise ReturnExc(self.ev(env, p.parse()))
                raise ReturnExc(0)
            if kw == 'GOTO':
                return prog.labels[toks[1][1]]
            if kw == 'GOSUB':
                label_pc = prog.labels[toks[1][1]]
                sub_args = []
                if len(toks) > 3 and toks[2] == ('op', ','):
                    vals, _ = parse_expr_list(toks, 3)
                    sub_args = [self.ev(env, v) for v in vals]
                saved_args, saved_vars = self._gosub_entry(env, label_pc, sub_args)
                gosub_stack.append((pc + 1, saved_args, saved_vars))
                return label_pc
            if kw == 'DIM':
                return self.exec_dim(env, toks, pc)
            if kw == 'FOR':
                return self.exec_for(env, toks, pc, for_stack)
            if kw == 'NEXT':
                return self.exec_next(env, pc, for_stack)
            if kw == 'IF':
                return self.exec_if(env, toks, pc, gosub_stack, for_stack)
            if kw == 'ELSE':
                return prog.jump.get(('end', pc), pc) + 1
            if kw == 'ELSEIF':
                # 前の分岐が実行された場合はここに落ちてくる
                if getattr(env, '_elseif_entry', None) == pc:
                    env._elseif_entry = None
                    return self.exec_if(env, toks, pc, gosub_stack, for_stack)
                return prog.jump.get(('end', pc), pc) + 1
            if kw == 'ENDIF':
                return pc + 1
            if kw in ('TCPCLIENT', 'TLSCLIENT', 'TCPSERVER', 'TCPSEND', 'TCPRECEIVE', 'TCPCLOSE', 'NTP', 'IDLE', 'SETTIME'):
                if kw == 'IDLE':
                    self.disp.pump(0.01)
                    return pc + 1
                if kw == 'TCPCLOSE':
                    vals, _ = parse_expr_list(toks, 1) if len(toks) > 2 else ([], 0)
                    if vals:
                        cid = int(self.ev(env, vals[0]))
                        c = getattr(self, 'conns', {}).pop(cid, None)
                        if c:
                            try: c[0].close()
                            except Exception: pass
                    elif getattr(self, 'listen_sock', None):
                        self.net_close_server()
                    else:
                        self.net_close()
                    return pc + 1
                if kw == 'NTP':
                    self.net_ntp()
                    return pc + 1
                if kw == 'SETTIME':
                    vals, _ = parse_expr_list(toks, 1)
                    args = [self.ev(env, v) for v in vals]
                    import datetime
                    try:
                        target = datetime.datetime.fromisoformat(str(args[0]))
                        self.clock_offset = (target - datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)).total_seconds()
                    except Exception:
                        pass
                    return pc + 1
                vals, _ = parse_expr_list(toks, 1)
                args = [self.ev(env, v) for v in vals]
                if kw == 'TCPCLIENT':
                    self.net_connect(str(args[0]), int(args[1]) if len(args) > 1 else 80)
                elif kw == 'TCPSERVER':
                    self.net_server(int(args[0]) if args else 80, int(args[1]) if len(args) > 1 else 1)
                elif kw == 'TLSCLIENT':
                    port = int(args[1]) if len(args) > 1 else 443
                    verify = bool(int(args[2])) if len(args) > 2 else False
                    self.net_connect(str(args[0]), port, tls=True, verify=verify)
                elif kw == 'TCPSEND':
                    if len(args) > 2:
                        self.net_accept_poll()
                        c = getattr(self, 'conns', {}).get(int(args[2]))
                        if c:
                            try: c[0].sendall(self._send_bytes(args))
                            except OSError: pass
                    else:
                        self.net_send(self._send_bytes(args))
                elif kw == 'TCPRECEIVE':
                    if len(args) > 2:
                        self.net_accept_poll()
                        c = getattr(self, 'conns', {}).get(int(args[2]))
                        if c:
                            n = min(int(args[1]), len(c[1]))
                            if n > 0:
                                self.mem[int(args[0]):int(args[0])+n] = bytes(c[1][:n])
                                del c[1][:n]
                    else:
                        self.net_receive(int(args[0]), int(args[1]))
                return pc + 1
            if kw == 'WAIT':
                p = ExprParser(toks, 1)
                n = self.ev(env, p.parse())
                self.wait_count += 1
                if self.max_waits and self.wait_count > self.max_waits:
                    raise EndExc()
                if self.key_script is not None:
                    self.apply_key_script()
                self.disp.pump(0 if os.environ.get('KMFAST') else n / 60.0)
                return pc + 1
            if kw in ('GPALETTE', 'PALETTE'):
                vals, _ = parse_expr_list(toks, 1)
                n, r, g, b = [int(self.ev(env, v)) for v in vals[:4]]
                self.disp.pal[n & 255] = (r, g, b)
                return pc + 1
            if kw == 'GCLS':
                if len(toks) > 2:
                    raise SyntaxError('GCLS takes no argument')
                self.disp.gcls(8)
                return pc + 1
            if kw in ('BOXFILL', 'LINE', 'CIRCLE', 'CIRCLEFILL'):
                self.exec_graphics(env, toks, kw)
                return pc + 1
            if kw == 'GCOLOR':
                p = ExprParser(toks, 1)
                self.disp.gcolor = int(self.ev(env, p.parse()))
                return pc + 1
            if kw == 'PSET':
                vals, _ = parse_expr_list(toks, 1)
                args = [self.ev(env, v) for v in vals]
                if len(args) >= 3:
                    x, y, c = int(args[0]), int(args[1]), int(args[2]) & 255
                elif len(args) == 2:
                    x, y, c = int(args[0]), int(args[1]), self.disp.gcolor
                elif len(args) == 1:
                    x, y = self.disp.point
                    c = int(args[0])
                else:
                    x, y = self.disp.point
                    c = self.disp.gcolor
                if 0 <= x < W and 0 <= y < H:
                    self.disp.img.set_at((x, y), self.disp.color(c))
                    self.disp._dirty = True
                self.disp.point = (x, y)
                return pc + 1
            if kw == 'POINT':
                vals, _ = parse_expr_list(toks, 1)
                self.disp.point = (int(self.ev(env, vals[0])),
                                   int(self.ev(env, vals[1])))
                return pc + 1
            if kw == 'PUTBMP':
                return self.exec_putbmp(env, toks, pc)
            if kw == 'GPRINT':
                return self.exec_gprint(env, toks, pc)
            if kw == 'PRINT':
                if len(toks) > 2:
                    p = ExprParser(toks, 1)
                    parts = [fmt_value(self.ev(env, p.parse()))]
                    while p.peek() in (('op', ';'), ('op', ',')):
                        p.next()
                        if p.peek()[0] == 'end':
                            break
                        parts.append(fmt_value(self.ev(env, p.parse())))
                    s = ''.join(parts)
                    trailing_semi = toks[-2] == ('op', ';')
                else:
                    s = ''
                    trailing_semi = False
                self.disp.print_text(s, newline=not trailing_semi)
                return pc + 1
            if kw == 'VAR':
                return pc + 1
            if kw == 'LET':
                return self.exec_assign_or_call(env, toks[1:], pc)
            if kw == 'FPUTC':
                vals, _ = parse_expr_list(toks, 1)
                self.call_func(env, 'FPUTC', vals)
                return pc + 1
        # assignment or method call statement
        return self.exec_assign_or_call(env, toks, pc)

    def apply_key_script(self):
        # [(wait_count, keys), ...] テスト用
        for wc, keys in self.key_script:
            if self.wait_count == wc:
                self.disp.keys = keys

    def exec_dim(self, env, toks, pc):
        # DIM NAME(d1) / DIM NAME(d1,d2) (複数可)
        p = ExprParser(toks, 1)
        while True:
            name = p.next()[1]
            env._check_declared(name)
            p.expect_op('(')
            dims = []
            while True:
                dims.append(int(self.ev(env, p.parse())) + 1)
                if p.peek() == ('op', ','):
                    p.next()
                    continue
                break
            p.expect_op(')')
            size = 1
            for d in dims:
                size *= d
            if env.instance and name in env.instance[1]:
                arrs = env.instance[1].setdefault('_arrays', {})
                addr = self.alloc(size * 4)
                self.addr_dims[addr] = dims
                arrs[name] = (dims, ('fheap' if name.endswith('#') else 'heap', addr))
                env.instance[1][name] = addr
            elif env.instance and isinstance(self.classes.get(env.instance[0]), ClassDef) and name in self.classes[env.instance[0]].static_names:
                key = (env.instance[0], name)
                if key not in self.static_arrays:
                    addr = self.alloc(size * 4)
                    self.addr_dims[addr] = dims
                    self.static_arrays[key] = (dims, ('fheap' if name.endswith('#') else 'heap', addr))
                    self.statics[key] = addr
                env.arrays[name] = self.static_arrays[key]
                env.vars[name] = self.statics[key]
            else:
                env.arrays[name] = (dims, ('fheap' if name.endswith('#') else 'heap', self.alloc(size * 4)))
            if p.peek() == ('op', ','):
                p.next()
                continue
            break
        return pc + 1

    def exec_for(self, env, toks, pc, for_stack):
        # FOR V = a TO b [STEP s]
        var = toks[1][1]
        p = ExprParser(toks, 3)  # skip FOR V =
        start = self.ev(env, p.parse())
        # expect TO
        if p.peek() == ('name', 'TO'):
            p.next()
        endv = self.ev(env, p.parse())
        step = 1
        if p.peek() == ('name', 'STEP'):
            p.next()
            step = self.ev(env, p.parse())
        env.set_var(var, start)
        if (step > 0 and start > endv) or (step < 0 and start < endv):
            return env.prog.loop_match.get(pc, pc) + 1
        for_stack.append({'type': 'for', 'var': var, 'end': endv, 'step': step, 'pc': pc, 'cont': env.prog.loop_match.get(pc, pc), 'brk': env.prog.loop_match.get(pc, pc) + 1})
        return pc + 1

    def exec_next(self, env, pc, for_stack):
        if not for_stack or for_stack[-1].get('type') != 'for':
            return pc + 1
        fr = for_stack[-1]
        fr['cont'] = pc
        fr['brk'] = pc + 1
        v = env.get_var(fr['var']) + fr['step']
        env.set_var(fr['var'], v)
        if (fr['step'] > 0 and v <= fr['end']) or (fr['step'] < 0 and v >= fr['end']):
            return fr['pc'] + 1
        for_stack.pop()
        return pc + 1

    def _loop_cond(self, env, toks, pos):
        # WHILE cond / UNTIL cond -> (kind, value)
        if pos < len(toks) and toks[pos] in (('name', 'WHILE'), ('name', 'UNTIL')):
            kind = toks[pos][1]
            p = ExprParser(toks, pos + 1)
            v = self.ev(env, p.parse())
            return kind, bool(v)
        return None, None

    def exec_do(self, env, toks, pc, for_stack):
        prog = env.prog
        end_pc = prog.loop_match.get(pc, pc)
        if toks[0] == ('name', 'WHILE'):
            # WHILE cond ... WEND 形式
            p = ExprParser(toks, 1)
            kind, val = 'WHILE', bool(self.ev(env, p.parse()))
        else:
            kind, val = self._loop_cond(env, toks, 1)
        if (kind == 'WHILE' and not val) or (kind == 'UNTIL' and val):
            if for_stack and for_stack[-1].get('pc') == pc:
                for_stack.pop()
            return end_pc + 1
        if not for_stack or for_stack[-1].get('pc') != pc:
            for_stack.append({'type': 'do', 'pc': pc, 'cont': end_pc, 'brk': end_pc + 1})
        return pc + 1

    def exec_loop_end(self, env, toks, pc, for_stack):
        prog = env.prog
        start_pc = prog.loop_match.get(pc, pc)
        kind, val = self._loop_cond(env, toks, 1)
        repeat = True
        if kind == 'WHILE':
            repeat = val
        elif kind == 'UNTIL':
            repeat = not val
        if repeat:
            return start_pc
        if for_stack and for_stack[-1].get('pc') == start_pc:
            for_stack.pop()
        return pc + 1

    def exec_if(self, env, toks, pc, gosub_stack, for_stack):
        prog = env.prog
        # THEN の位置を探す
        then_pos = None
        for i, t in enumerate(toks):
            if t == ('name', 'THEN'):
                then_pos = i
                break
        if then_pos is None:
            raise SyntaxError('IF without THEN')
        p = ExprParser(toks, 1)
        cond = self.ev(env, p.parse())
        rest = toks[then_pos + 1:]
        if len(rest) <= 1:
            # ブロックIF
            if cond:
                return pc + 1
            target = prog.jump.get(pc, pc)
            if prog.stmts[target][0].upper().startswith('ELSEIF'):
                env._elseif_entry = target
                return target
            return target + 1
        # 1行IF (THEN 文1:文2 は全部条件付き、ELSE対応)
        else_rest = None
        for idx, t in enumerate(rest):
            if t == ('name', 'ELSE'):
                else_rest = rest[idx + 1:]
                rest = rest[:idx]
                break
        if not cond and else_rest is not None:
            rest = else_rest
            cond = True
        if cond:
            if rest[0][0] == 'num':
                raise RuntimeError('THEN line number not supported')
            subs = [[]]
            for t in rest:
                if t == ('op', ':'):
                    subs.append([])
                else:
                    subs[-1].append(t)
            return self._exec_subs(env, subs, pc, gosub_stack, for_stack)
        return pc + 1

    def _exec_subs(self, env, subs, pc, gosub_stack, for_stack):
        # 1行IFのTHEN以降の文列。途中のGOSUBからは残りの文へ戻る
        for idx, sub in enumerate(subs):
            if not sub:
                continue
            result = self.exec_tokens(env, sub + [('end', '')], pc, gosub_stack, for_stack)
            if result != pc + 1:
                if sub[0] == ('name', 'GOSUB') and idx + 1 < len(subs) and gosub_stack:
                    _rpc, saved_args, saved_vars = gosub_stack[-1]
                    gosub_stack[-1] = (('cont', pc, subs[idx + 1:]), saved_args, saved_vars)
                return result
        return pc + 1

    def exec_tokens(self, env, toks, pc, gosub_stack, for_stack):
        # 1行IFのTHEN以降など、トークン列を文として実行
        self._validate_stmt_args(toks)
        first = toks[0]
        if first[0] == 'name' and toks[1][0] == 'end' and first[1] in env.prog.labels:
            # IF ... THEN ラベル (GOTO省略)
            return env.prog.labels[first[1]]
        if first == ('name', 'GOTO'):
            return env.prog.labels[toks[1][1]]
        if first == ('name', 'GOSUB'):
            label_pc = env.prog.labels[toks[1][1]]
            sub_args = []
            if len(toks) > 3 and toks[2] == ('op', ','):
                vals, _ = parse_expr_list(toks, 3)
                sub_args = [self.ev(env, v) for v in vals]
            saved_args, saved_vars = self._gosub_entry(env, label_pc, sub_args)
            gosub_stack.append((pc + 1, saved_args, saved_vars))
            return label_pc
        if first == ('name', 'RETURN'):
            if len(toks) > 2 and toks[1][0] != 'end':
                p = ExprParser(toks, 1)
                raise ReturnExc(self.ev(env, p.parse()))
            raise ReturnExc(0)
        if first == ('name', 'CONTINUE'):
            return for_stack[-1]['cont'] if for_stack else pc + 1
        if first == ('name', 'BREAK'):
            return for_stack.pop()['brk'] if for_stack else pc + 1
        if first == ('name', 'DIM'):
            return self.exec_dim(env, toks, pc)
        if first == ('name', 'PRINT'):
            if toks[1][0] == 'end':
                self.disp.print_text('')
                return pc + 1
            p = ExprParser(toks, 1)
            parts = [fmt_value(self.ev(env, p.parse()))]
            while p.peek() in (('op', ';'), ('op', ',')):
                p.next()
                if p.peek()[0] == 'end':
                    break
                parts.append(fmt_value(self.ev(env, p.parse())))
            s = ''.join(parts)
            sig = [t for t in toks if t[0] != 'end']
            self.disp.print_text(s, newline=not sig or sig[-1] != ('op', ';'))
            return pc + 1
        if first == ('name', 'SOUND'):
            self.exec_sound(env, toks)
            return pc + 1
        if first == ('name', 'MUSIC'):
            vals, _ = parse_expr_list(toks, 1)
            if vals:
                self.disp.play_music(str(self.ev(env, vals[0])))
            return pc + 1
        if first == ('name', 'SYSTEM'):
            self.system_statement(env, toks)
            return pc + 1
        if first[0] == 'name' and first[1] in ('PLAY',) + ('OUT', 'OUT8H', 'OUT8L', 'OUT16', 'PWM', 'I2C', 'I2CWRITE', 'I2CWRITEDATA', 'I2CREADDATA', 'SPI', 'SPIWRITE', 'SPIWRITEDATA', 'SPIREADDATA', 'SPISWAPDATA', 'USEPCG'):
            return pc + 1
        if first == ('name', 'POKE'):
            vals, _ = parse_expr_list(toks, 1)
            a = int(self.ev(env, vals[0]))
            if 0 <= a < len(self.mem):
                self.mem[a] = int(self.ev(env, vals[1])) & 255
            return pc + 1
        if first[0] == 'name' and first[1] in ('TCPCLIENT', 'TLSCLIENT', 'TCPSEND', 'TCPRECEIVE', 'TCPCLOSE', 'IDLE'):
            if first[1] == 'IDLE':
                self.disp.pump(0.01)
                return pc + 1
            if first[1] == 'TCPCLOSE':
                self.net_close()
                return pc + 1
            vals, _ = parse_expr_list(toks, 1)
            args = [self.ev(env, v) for v in vals]
            if first[1] == 'TCPCLIENT':
                self.net_connect(str(args[0]), int(args[1]) if len(args) > 1 else 80)
            elif first[1] == 'TLSCLIENT':
                port = int(args[1]) if len(args) > 1 else 443
                verify = bool(int(args[2])) if len(args) > 2 else False
                self.net_connect(str(args[0]), port, tls=True, verify=verify)
            elif first[1] == 'TCPSEND':
                self.net_send(self._send_bytes(args))
            elif first[1] == 'TCPRECEIVE':
                self.net_receive(int(args[0]), int(args[1]))
            return pc + 1
        if first == ('name', 'DRAWCOUNT'):
            self.exec_drawcount(env, toks)
            return pc + 1
        if first == ('name', 'END'):
            raise EndExc()
        if first == ('name', 'COLOR'):
            p = ExprParser(toks, 1)
            self.disp.text_color = int(self.ev(env, p.parse()))
            return pc + 1
        if first == ('name', 'CURSOR'):
            vals, _ = parse_expr_list(toks, 1)
            self.disp.text_x = int(self.ev(env, vals[0]))
            self.disp.text_y = int(self.ev(env, vals[1]))
            return pc + 1
        if first == ('name', 'IF'):
            return self.exec_if(env, toks, pc, gosub_stack, for_stack)
        if first == ('name', 'PUTBMP'):
            return self.exec_putbmp(env, toks, pc)
        if first == ('name', 'GPRINT'):
            return self.exec_gprint(env, toks, pc)
        if first[0] == 'name' and first[1] in ('BOXFILL', 'LINE', 'CIRCLE', 'CIRCLEFILL'):
            self.exec_graphics(env, toks, first[1])
            return pc + 1
        if first == ('name', 'GCOLOR'):
            p = ExprParser(toks, 1)
            self.disp.gcolor = int(self.ev(env, p.parse()))
            return pc + 1
        if first[0] == 'name' and first[1] in ('POINT', 'GCLS', 'GPALETTE', 'PALETTE'):
            vals, _ = parse_expr_list(toks, 1) if len(toks) > 2 else ([], 1)
            v = [int(self.ev(env, x)) for x in vals]
            if first[1] == 'POINT':
                self.disp.point = (v[0], v[1])
            elif first[1] == 'GCLS':
                if v:
                    raise SyntaxError('GCLS takes no argument')
                self.disp.gcls(8)
            else:
                self.disp.pal[v[0] & 255] = (v[1], v[2], v[3])
            return pc + 1
        if first[0] == 'name' and first[1] in ('PSET', 'CLS', 'WAIT', 'USEGRAPHIC', 'WIDTH',
                'RESTORE', 'PCG', 'FOPEN', 'FCLOSE', 'FILE', 'FPRINT', 'FPUT', 'FSEEK',
                'SETDIR', 'FRENAME', 'MKDIR', 'PLAYWAVE', 'USETIMER', 'TIMER', 'CORETIMER',
                'INTERRUPT', 'TCPSERVER', 'NTP', 'SETTIME', 'POKE16', 'POKE32', 'FGET', 'DELETE', 'DELAYMS', 'DELAYUS',
                'FREMOVE', 'FPUTC', 'VAR', 'USECLASS', 'REM', 'LET', 'BGCOLOR', 'SCROLL'):
            return self.exec_stmt(env, pc, gosub_stack, for_stack, toks_override=toks)
        self.exec_assign_or_call(env, toks, pc)
        return pc + 1

    def exec_putbmp(self, env, toks, pc):
        # PUTBMP x,y,w,h,DATAADDRESS(label)[+n]
        vals, _ = parse_expr_list(toks, 1)
        x, y, w, h = [int(self.ev(env, v)) for v in vals[:4]]
        prog = env.prog
        if vals[4][0] == 'var' and vals[4][1] in prog.cdata:
            # PUTBMP x,y,w,h,ラベル 形式
            data = prog.cdata[vals[4][1]]
            start = 0
        else:
            addr = int(self.ev(env, vals[4]))
            idx = addr // 0x100000 - 1
            offset = addr % 0x100000
            label = prog.cdata_order[idx]
            data = prog.cdata.get(label, b'')
            # DATAADDRESS+6 はヘッダ6バイト分。実データは先頭から
            start = max(0, offset - 6)
        self.disp.putbmp(x, y, w, h, data[start:])
        return pc + 1

    def exec_gprint(self, env, toks, pc):
        # GPRINT [x,y,]fg,bg,"text"  (座標省略時は前回の続き)
        parts = [[]]
        depth = 0
        for t in toks[1:]:
            if t[0] == 'end':
                break
            if t == ('op', '('):
                depth += 1
            elif t == ('op', ')'):
                depth -= 1
            if t == ('op', ',') and depth == 0:
                parts.append([])
            else:
                parts[-1].append(t)
        def val(part):
            if not part:
                return None
            p = ExprParser(part + [('end', '')], 0)
            return self.ev(env, p.parse())
        gx, gy = getattr(self.disp, 'gprint_pos', (0, 0))
        if len(parts) >= 5:
            x = val(parts[0]); y = val(parts[1])
            fg = val(parts[2]); bg = val(parts[3]); s = val(parts[4])
            x = gx if x is None else int(x)
            y = gy if y is None else int(y)
        elif len(parts) == 4 and not parts[0]:
            x, y = gx, gy
            fg = val(parts[1]); bg = val(parts[2]); s = val(parts[3])
        else:
            x, y = gx, gy
            fg = val(parts[0]) if len(parts) > 0 else 7
            bg = val(parts[1]) if len(parts) > 1 else -1
            s = val(parts[2]) if len(parts) > 2 else ''
        fg = 7 if fg is None else int(fg)
        bg = -1 if bg is None else int(bg)
        s = '' if s is None else str(s)
        self.disp.text8(x, y, s, fg, bg)
        self.disp.gprint_pos = (x + len(s) * 8, y)
        return pc + 1

    def exec_assign_or_call(self, env, toks, pc):
        # NEW(CLASS,args) を含む代入に対応するため右辺を特別扱い
        # 左辺: NAME / NAME(idx) / NAME.FIELD
        name = toks[0][1]
        pos = 1
        target = None
        if toks[pos] == ('op', '.'):
            member = toks[pos + 1][1]
            if toks[pos + 2] == ('op', '('):
                p = ExprParser(toks, 0)
                self.ev(env, p.parse())
                return pc + 1
            target = ('field', name, member)
            pos += 2
        elif toks[pos] == ('op', '(') and (name in env.arrays or
                (env.instance and '_arrays' in env.instance[1] and name in env.instance[1]['_arrays'])):
            p = ExprParser(toks, 1)
            argnodes = p.parse_args()
            idx = [int(self.ev(env, a)) for a in argnodes]
            target = ('array', name, idx)
            pos = p.pos
        else:
            target = ('var', name)
        if toks[pos] != ('op', '='):
            # 式文 (メソッド呼び出し等)
            p = ExprParser(toks, 0)
            self.ev(env, p.parse())
            if p.peek()[0] != 'end':
                raise SyntaxError(f'syntax error: {toks[p.pos][1]}')
            return pc + 1
        # 右辺
        rest = toks[pos + 1:]
        if rest[0] == ('name', 'NEW'):
            p = ExprParser(rest, 1)
            p.expect_op('(')
            classname = p.next()[1]
            args = []
            while p.peek() == ('op', ','):
                p.next()
                args.append(self.ev(env, p.parse()))
            p.expect_op(')')
            value = self.new_instance(env, classname, args)
        else:
            p = ExprParser(toks, pos + 1)
            value = self.ev(env, p.parse())
            if p.peek()[0] != 'end':
                raise SyntaxError(f'syntax error: {toks[p.pos][1]}')
        if target[0] == 'var':
            env.set_var(target[1], value)
        elif target[0] == 'array':
            if target[1] in env.arrays:
                self.arr_set(env.arrays[target[1]], target[2], value)
            else:
                self.arr_set(env.instance[1]['_arrays'][target[1]], target[2], value)
        elif target[0] == 'field':
            obj = env.get_var(target[1])
            if isinstance(obj, tuple) and obj[0] == 'obj':
                obj[2][target[2]] = value
        return pc + 1

# ---------------- class definition ----------------
class ClassDef:
    def __init__(self, path, prog=None, name=None):
        self.name = name or os.path.splitext(os.path.basename(path))[0].upper()
        self.prog = prog if prog is not None else Program(path)
        self.prog.validate_declarations()
        self.fields = {}
        self.static_names = []
        self.methods = {}   # name -> (start_pc, end_pc)
        cur = None
        for idx, (text, _) in enumerate(self.prog.stmts):
            up = text.upper()
            m = re.match(r'(?:FIELD|STATIC)\s+(?:(?:PUBLIC|PRIVATE)\s+)?(.+)', up)
            if m:
                names = [n.strip() for n in m.group(1).split(',')]
                if up.startswith('FIELD'):
                    for n in names:
                        self.fields[n] = '' if n.endswith('$') else 0
                else:
                    self.static_names += names
                continue
            m = re.match(r'USEVAR\s+(.+)', up)
            if m and cur is None:
                self.static_names += [n.strip() for n in m.group(1).split(',')]
                continue
            m = re.match(r'METHOD\s+(\w+\$?)', up)
            if m:
                if cur:
                    self.methods[cur] = (self.methods[cur][0], idx)
                cur = m.group(1)
                self.methods[cur] = (idx + 1, len(self.prog.stmts))
        self.prog.method_pcs = {n: v[0] for n, v in self.methods.items()}
        # FIELD/STATIC宣言行は実行時に何もしないよう素通りさせる
        # (exec_stmtで未対応キーワードとして代入扱いにならないよう除外)
        self.prog.stmts = [
            (('REM ' + t) if re.match(r'(FIELD|STATIC|METHOD|USEVAR)\b', t.upper()) else t, ln)
            for t, ln in self.prog.stmts
        ]

# ---------------- main ----------------
def usage_text():
    if sys.platform.startswith('win'):
        cmd = 'py'
        req = 'Requires: Python3 + pygame-ce (py -m pip install pygame-ce)'
    else:
        cmd = 'python3'
        req = 'Requires: Python3 + pygame (sudo apt install python3-pygame fonts-noto-cjk)'
    return f"""Usage: {cmd} kmbasic.py PROGRAM.BAS [options]

Options:
  --help, -h          Show this help
  --mode PU|P         Machine mode (default: PU)
                        PU: Type PU (336x216)
                        P : Type P (320x240)
  --scale N           Screen scale factor (default: 3)
  --frameskip N       Frame skip for drawing (default: 1)

Keys: Arrows=move, F=Fire, S=Start
{req}
"""

def main():
    args = sys.argv[1:]
    if not args or '--help' in args or '-h' in args:
        print(usage_text())
        return
    path = args[0]
    scale = 3
    headless = '--headless' in args
    screenshot = None
    if '--scale' in args:
        scale = int(args[args.index('--scale') + 1])
    frameskip = 1
    if '--frameskip' in args:
        frameskip = int(args[args.index('--frameskip') + 1])
    mode = 'PU'
    for opt in ('--mode', '--type'):
        if opt in args:
            mode = args[args.index(opt) + 1].upper()
    if '--screenshot' in args:
        screenshot = args[args.index('--screenshot') + 1]
    disp = Display(headless=headless, scale=scale, frameskip=frameskip, mode=mode)
    disp.title_file = os.path.basename(path + ('.BAS' if not os.path.exists(path) and os.path.exists(path + '.BAS') else ''))
    if disp.screen:
        disp.update_title()
    interp = Interpreter(disp)
    if '--keys' in args:
        # 例: --keys 5:16,10:0,12:8  (WAIT回数:キー値)
        spec = args[args.index('--keys') + 1]
        interp.key_script = []
        for part in spec.split(','):
            wc, kv = part.split(':')
            interp.key_script.append((int(wc), int(kv)))
    if '--max-waits' in args:
        interp.max_waits = int(args[args.index('--max-waits') + 1])
    if not os.path.exists(path) and os.path.exists(path + '.BAS'):
        path = path + '.BAS'
    if not os.path.exists(path):
        print(f'ファイルが見つかりません: {path}')
        return
    prog = Program(path)
    reboot = False
    try:
        interp.run(prog)
    except RebootExc:
        # SYSTEM(202): hardware reboot. On PC, end the program and
        # close the pygame window (no Hit Any Key).
        reboot = True
    except KeyboardInterrupt:
        pass
    except Exception as e:
        msg = str(e)
        print(msg)
        disp.print_text(msg)
    if '--dump-text' in args:
        with open(args[args.index('--dump-text') + 1], 'w') as f:
            for row in disp.tvram[:disp.text_rows]:
                f.write(''.join(chr(c) if 32 <= c < 127 else ' ' for c in row[:disp.text_width]).rstrip() + '\n')
    if screenshot:
        surf = disp.pg.transform.scale(disp.img, (W * scale, H * scale))
        disp.pg.image.save(surf, screenshot)
        print('saved', screenshot)
        return
    if not reboot:
        disp.hit_any_key()
    if disp.screen:
        disp._close()

if __name__ == '__main__':
    main()
