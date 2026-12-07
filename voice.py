"""
voice.py — optional spoken dialogue using the computer's own text-to-speech
voices (offline; on Windows these are the built-in voices such as David and Zira).

AI DISCLOSURE: Written by Claude (Anthropic) at Khachiun's request on
2026-11-30. Needs the optional library pyttsx3:  py -m pip install pyttsx3
If pyttsx3 or a voice is missing, the game simply runs without voices.

Speech runs in its own thread so the game never freezes while someone talks.
If several lines are queued, only the newest is spoken.
"""

import queue
import threading

# speaker -> (wants a female voice?, words per minute)
SPEAKERS = {
    "victoria": (True, 165),
    "eleanor": (True, 135),
    "daniel": (False, 150),
    "thomas": (False, 185),
    "player": (False, 160),
    "narrator": (False, 135),
}
FEMALE_HINTS = ("zira", "hazel", "susan", "female", "eva", "helena", "linda", "catherine")


class Voice:
    def __init__(self):
        self.enabled = True
        self.available = False
        self._queue = queue.Queue()
        try:
            import pyttsx3
        except Exception:
            return
        self.available = True
        threading.Thread(target=self._run, args=(pyttsx3,), daemon=True).start()

    def say(self, text, speaker="narrator"):
        if self.available and self.enabled and text.strip():
            self._queue.put((text, speaker))

    def toggle(self):
        """V key: voices on or off."""
        self.enabled = not self.enabled

    def _pick_voices(self, engine):
        voices = engine.getProperty("voices") or []
        female = [v for v in voices if any(h in (v.name or "").lower() for h in FEMALE_HINTS)]
        male = [v for v in voices if v not in female]
        fallback = voices[0].id if voices else None
        return ((female[0].id if female else fallback), (male[0].id if male else fallback))

    def _run(self, pyttsx3):
        try:
            try:
                import comtypes                       # Windows: COM must start in this thread
                comtypes.CoInitialize()
            except Exception:
                pass
            engine = pyttsx3.init()
            female_id, male_id = self._pick_voices(engine)
        except Exception:
            self.available = False
            return
        while True:
            item = self._queue.get()
            while not self._queue.empty():           # skip lines the player clicked past
                item = self._queue.get_nowait()
            if not self.enabled:
                continue
            text, speaker = item
            wants_female, rate = SPEAKERS.get(speaker, SPEAKERS["narrator"])
            try:
                voice_id = female_id if wants_female else male_id
                if voice_id:
                    engine.setProperty("voice", voice_id)
                engine.setProperty("rate", rate)
                engine.say(text)
                engine.runAndWait()
            except Exception:
                self.available = False
                return
