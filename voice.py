import sys

ASYNC = 1   # SAPI flag: return immediately, speak in the background
PURGE = 2   # SAPI flag: stop the line that is currently being spoken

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


def sapi_rate(words_per_minute):
    """SAPI speed goes from -10 (slow) to 10 (fast); 0 is about 160 words per minute."""
    return max(-10, min(10, round((words_per_minute - 160) / 10)))


class Voice:
    def __init__(self):
        self.enabled = True
        self.available = False
        self.engine = None
        if sys.platform != "win32":
            return
        try:
            import comtypes.client
            self.engine = comtypes.client.CreateObject("SAPI.SpVoice")
            self.female, self.male = self._pick_voices()
            self.available = True
        except Exception as error:               # no comtypes or no speech engine
            print("Voices off:", error)

    def _pick_voices(self):
        voices = list(self.engine.GetVoices())
        female = [v for v in voices if any(h in v.GetDescription().lower() for h in FEMALE_HINTS)]
        male = [v for v in voices if v not in female]
        default = voices[0] if voices else None
        return (female[0] if female else default), (male[0] if male else default)

    def say(self, text, speaker="narrator"):
        if not (self.available and self.enabled and text.strip()):
            return
        wants_female, wpm = SPEAKERS.get(speaker, SPEAKERS["narrator"])
        try:
            voice = self.female if wants_female else self.male
            if voice is not None:
                self.engine.Voice = voice
            self.engine.Rate = sapi_rate(wpm)
            self.engine.Speak(text, ASYNC | PURGE)
        except Exception as error:                # skip this line, keep trying later ones
            print("Could not speak a line:", error)

    def stop(self):
        """Cut off the current line."""
        if self.available:
            try:
                self.engine.Speak("", ASYNC | PURGE)
            except Exception:
                pass

    def toggle(self):
        """V key: voices on or off."""
        self.enabled = not self.enabled
        if not self.enabled:
            self.stop()
