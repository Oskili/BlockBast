import pygame
import math
import struct


class SoundManager:
    def __init__(self):
        self.enabled = True
        self.sounds = {}
        self.bgm_sound = None
        self.bgm_channel = None
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
            self._generate_sounds()
            self._generate_bgm()
        except Exception:
            self.enabled = False

    def _generate_sounds(self):
        self.sounds["place"] = self._make_tone(440, 0.08, 0.25)
        self.sounds["clear"] = self._make_tone(660, 0.15, 0.35)
        self.sounds["combo"] = self._make_tone(880, 0.2, 0.45)
        self.sounds["gameover"] = self._make_tone(220, 0.4, 0.3)
        self.sounds["click"] = self._make_tone(550, 0.05, 0.18)
        self.sounds["rotate"] = self._make_tone(700, 0.06, 0.20)
        self.sounds["fever"] = self._make_tone(1100, 0.25, 0.40)

        # Pentatonic scale for combos: C5, D5, E5, G5, A5, C6, D6, E6
        pentatonic_freqs = [523.25, 587.33, 659.25, 783.99, 880.00, 1046.50, 1174.66, 1318.51]
        for i, freq in enumerate(pentatonic_freqs, 1):
            self.sounds[f"combo_{i}"] = self._make_tone(freq, 0.18, 0.35 + min(0.15, i * 0.02))

    def _make_tone(self, freq, duration, volume=0.3):
        mix = pygame.mixer.get_init()
        sample_rate = mix[0] if mix else 44100
        n_samples = int(sample_rate * duration)
        buf = bytearray(n_samples * 4)
        max_amp = 32767 * volume
        for i in range(n_samples):
            t = i / sample_rate
            envelope = max(0.0, 1.0 - t / duration)
            # Add subtle harmonic overtone for juicier arcade chime
            sig = 0.8 * math.sin(2 * math.pi * freq * t) + 0.2 * math.sin(4 * math.pi * freq * t)
            val = int(max_amp * envelope * sig)
            val_int = max(-32768, min(32767, val))
            struct.pack_into("<hh", buf, i * 4, val_int, val_int)
        return pygame.mixer.Sound(buffer=bytes(buf))

    def _generate_bgm(self):
        mix = pygame.mixer.get_init()
        sample_rate = mix[0] if mix else 44100
        progression = [
            ([261.63, 329.63, 392.00, 523.25], 2.0),
            ([196.00, 246.94, 293.66, 392.00], 2.0),
            ([220.00, 261.63, 329.63, 440.00], 2.0),
            ([174.61, 220.00, 261.63, 349.23], 2.0),
        ]
        total_duration = sum(dur for _, dur in progression)
        n_total_samples = int(sample_rate * total_duration)
        buf = bytearray(n_total_samples * 4)
        volume = 0.08

        curr_sample = 0
        for chord_freqs, chord_dur in progression:
            chord_samples = int(sample_rate * chord_dur)
            for i in range(chord_samples):
                t_local = i / sample_rate
                env = math.sin(math.pi * (i / chord_samples)) ** 1.5
                sample_val = 0.0
                for freq in chord_freqs:
                    sig = math.sin(2 * math.pi * freq * t_local) + 0.2 * math.sin(4 * math.pi * freq * t_local)
                    sample_val += sig
                sample_val = (sample_val / len(chord_freqs)) * env * 32767 * volume
                val_int = int(max(-32768, min(32767, sample_val)))
                idx = (curr_sample + i) * 4
                struct.pack_into("<hh", buf, idx, val_int, val_int)
            curr_sample += chord_samples

        self.bgm_sound = pygame.mixer.Sound(buffer=bytes(buf))

    def start_bgm(self):
        if self.enabled and self.bgm_sound and (self.bgm_channel is None or not self.bgm_channel.get_busy()):
            self.bgm_channel = self.bgm_sound.play(loops=-1)

    def stop_bgm(self):
        if self.bgm_channel:
            self.bgm_channel.stop()

    def play(self, name):
        if self.enabled and name in self.sounds:
            self.sounds[name].play()

    def play_combo(self, combo_level):
        if not self.enabled:
            return
        idx = max(1, min(8, combo_level))
        key = f"combo_{idx}"
        if key in self.sounds:
            self.sounds[key].play()
        elif "combo" in self.sounds:
            self.sounds["combo"].play()

    def toggle(self):
        self.enabled = not self.enabled
        if self.enabled:
            self.start_bgm()
        else:
            self.stop_bgm()
        return self.enabled
