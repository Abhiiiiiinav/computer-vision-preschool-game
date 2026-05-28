"""
AudioManager — Sound Effects & Audio Feedback
================================================
Manages game audio via Pygame mixer with graceful fallback.

Usage:
    from src.ui.audio_manager import AudioManager
    audio = AudioManager()
    audio.play_correct()
    audio.play_incorrect()
"""

import os
from typing import Optional


class AudioManager:
    """Manages game audio with Pygame mixer.

    Args:
        sounds_dir: Path to directory containing sound files.
        volume: Default volume (0.0 to 1.0).
        enabled: Whether audio is enabled.
    """

    def __init__(
        self,
        sounds_dir: str = "assets/sounds",
        volume: float = 0.7,
        enabled: bool = True
    ):
        self.sounds_dir = sounds_dir
        self.volume = max(0.0, min(1.0, volume))
        self.enabled = enabled

        self._mixer_available = False
        self._sounds = {}

        # Try to initialize pygame mixer
        if self.enabled:
            self._init_mixer()

    def _init_mixer(self) -> None:
        """Initialize Pygame mixer with error handling."""
        try:
            import pygame
            pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
            self._mixer_available = True
            pygame.mixer.music.set_volume(self.volume)
            print("[AUDIO] Pygame mixer initialized")
            self._load_sounds()
        except ImportError:
            print("[AUDIO] Pygame not installed — audio disabled")
            self._mixer_available = False
        except Exception as e:
            print(f"[AUDIO] Mixer init failed: {e} — audio disabled")
            self._mixer_available = False

    def _load_sounds(self) -> None:
        """Load all sound files from the sounds directory."""
        if not self._mixer_available:
            return

        import pygame

        sound_files = {
            "correct": "correct.wav",
            "incorrect": "incorrect.wav",
            "game_start": "game_start.wav",
            "game_end": "game_end.wav",
        }

        for key, filename in sound_files.items():
            filepath = os.path.join(self.sounds_dir, filename)
            if os.path.exists(filepath):
                try:
                    self._sounds[key] = pygame.mixer.Sound(filepath)
                    self._sounds[key].set_volume(self.volume)
                    print(f"[AUDIO] Loaded: {filename}")
                except Exception as e:
                    print(f"[AUDIO] Failed to load {filename}: {e}")
            else:
                # Generate a simple beep as fallback
                self._sounds[key] = self._generate_beep(key)

    def _generate_beep(self, sound_type: str) -> Optional[object]:
        """Generate a simple sine wave beep as fallback sound.

        Args:
            sound_type: Type of sound to generate.

        Returns:
            Pygame Sound object, or None.
        """
        if not self._mixer_available:
            return None

        try:
            import pygame
            import numpy as np

            sample_rate = 22050
            duration = 0.3  # seconds

            # Different frequencies for different sounds
            freq_map = {
                "correct": 880,      # High A — cheerful
                "incorrect": 220,    # Low A — gentle
                "game_start": 660,   # E — energetic
                "game_end": 440,     # A — neutral
            }
            freq = freq_map.get(sound_type, 440)

            t = np.linspace(0, duration, int(sample_rate * duration), endpoint=False)

            if sound_type == "correct":
                # Rising tone (cheerful)
                wave = np.sin(2 * np.pi * freq * t) * 0.5
                wave += np.sin(2 * np.pi * (freq * 1.5) * t) * 0.3
                # Fade out
                fade = np.linspace(1.0, 0.0, len(t))
                wave *= fade
            elif sound_type == "incorrect":
                # Gentle descending tone
                freq_sweep = np.linspace(freq * 1.5, freq * 0.8, len(t))
                wave = np.sin(2 * np.pi * freq_sweep * t / sample_rate * np.cumsum(np.ones_like(t))) * 0.3
                fade = np.linspace(1.0, 0.0, len(t))
                wave *= fade
            else:
                wave = np.sin(2 * np.pi * freq * t) * 0.4
                fade = np.linspace(1.0, 0.0, len(t))
                wave *= fade

            # Convert to 16-bit integer
            wave_int = (wave * 32767).astype(np.int16)
            # Make stereo
            stereo = np.column_stack((wave_int, wave_int))

            sound = pygame.sndarray.make_sound(stereo)
            sound.set_volume(self.volume)
            return sound
        except Exception as e:
            print(f"[AUDIO] Could not generate beep for {sound_type}: {e}")
            return None

    # ──────────────────────────────────────────────────────
    # PLAYBACK
    # ──────────────────────────────────────────────────────

    def _play(self, sound_key: str) -> None:
        """Play a sound by key."""
        if not self.enabled or not self._mixer_available:
            return
        sound = self._sounds.get(sound_key)
        if sound:
            try:
                sound.play()
            except Exception:
                pass

    def play_correct(self) -> None:
        """Play the correct answer sound."""
        self._play("correct")

    def play_incorrect(self) -> None:
        """Play the incorrect answer sound."""
        self._play("incorrect")

    def play_game_start(self) -> None:
        """Play the game start sound."""
        self._play("game_start")

    def play_game_end(self) -> None:
        """Play the game end sound."""
        self._play("game_end")

    # ──────────────────────────────────────────────────────
    # CONTROLS
    # ──────────────────────────────────────────────────────

    def set_volume(self, volume: float) -> None:
        """Set volume for all sounds.

        Args:
            volume: Volume level (0.0 to 1.0).
        """
        self.volume = max(0.0, min(1.0, volume))
        for sound in self._sounds.values():
            if sound:
                try:
                    sound.set_volume(self.volume)
                except Exception:
                    pass

    def toggle_mute(self) -> bool:
        """Toggle audio on/off.

        Returns:
            New enabled state.
        """
        self.enabled = not self.enabled
        print(f"[AUDIO] {'Enabled' if self.enabled else 'Muted'}")
        return self.enabled

    def is_available(self) -> bool:
        """Check if audio system is available."""
        return self._mixer_available

    def cleanup(self) -> None:
        """Clean up mixer resources."""
        if self._mixer_available:
            try:
                import pygame
                pygame.mixer.quit()
            except Exception:
                pass
