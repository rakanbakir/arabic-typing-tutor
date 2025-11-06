#!/usr/bin/env python3

"""
Arabic Typing Tutor - Audio Feedback Module
"""

import pygame
import threading
import time
import math
import random
from logging_system import get_logger

# Check if pygame is available
try:
    pygame.mixer.init(frequency=44100, size=-16, channels=1, buffer=256)
    PYGAME_AVAILABLE = True
except ImportError:
    PYGAME_AVAILABLE = False
    print("Warning: pygame not available, audio feedback will be disabled")
except Exception as e:
    PYGAME_AVAILABLE = False
    print(f"Warning: Failed to initialize pygame mixer: {e}")

audio_logger = get_logger('audio')

class AudioFeedback:
    """Handles audio feedback for the typing tutor."""

    def __init__(self):
        audio_logger.info("Initializing audio feedback system")
        self.enabled = PYGAME_AVAILABLE
        self.volume = 0.3  # Lower volume for more natural sound

        if not self.enabled:
            audio_logger.warning("Audio feedback disabled - pygame not available")
            return

        try:
            audio_logger.debug("Pygame mixer initialized successfully")
        except Exception as e:
            audio_logger.error(f"Failed to initialize pygame mixer: {e}")
            self.enabled = False
            return

        # Cache for generated sounds
        self._sound_cache = {}

        # Create realistic keyboard sounds
        audio_logger.debug("Creating and caching audio samples")
        self.key_press_sound = self._get_cached_sound('key_press', self._create_keyboard_click)
        self.correct_sound = self._get_cached_sound('correct', self._create_soft_click)
        self.incorrect_sound = self._get_cached_sound('incorrect', self._create_error_buzz)
        self.completion_sound = self._get_cached_sound('completion', self._create_success_melody)

        # Sound timing control
        self.last_key_press_time = 0
        self.min_key_press_interval = 0.05  # Minimum 50ms between key sounds

        audio_logger.info("Audio feedback system initialized successfully")

    def _get_cached_sound(self, sound_name: str, sound_generator):
        """Get a sound from cache or generate and cache it."""
        if sound_name not in self._sound_cache:
            audio_logger.debug(f"Generating and caching sound: {sound_name}")
            self._sound_cache[sound_name] = sound_generator()
        return self._sound_cache[sound_name]

    def _create_keyboard_click(self):
        """Create a realistic keyboard click sound."""
        sample_rate = 44100
        duration = 0.08  # Very short click
        num_samples = int(sample_rate * duration)

        import math
        import random

        samples = []
        # Create a sharp attack with noise and harmonics
        for i in range(num_samples):
            t = i / sample_rate
            # Main click with multiple frequencies
            click = (math.sin(2 * math.pi * 1200 * t) * 0.3 +  # High frequency click
                    math.sin(2 * math.pi * 800 * t) * 0.2 +   # Mid frequency
                    math.sin(2 * math.pi * 400 * t) * 0.1)    # Low frequency

            # Add some noise for realism
            noise = (random.random() - 0.5) * 0.1

            # Sharp attack, quick decay
            envelope = math.exp(-t * 25)  # Fast decay

            sample = int(127 + 127 * (click + noise) * envelope)
            samples.append(sample)

        sound_bytes = bytes(samples)
        return pygame.mixer.Sound(sound_bytes)

    def _create_soft_click(self):
        """Create a soft, pleasant click for correct typing."""
        sample_rate = 44100
        duration = 0.06
        num_samples = int(sample_rate * duration)

        import math

        samples = []
        for i in range(num_samples):
            t = i / sample_rate
            # Soft click with gentle harmonics
            click = (math.sin(2 * math.pi * 1000 * t) * 0.4 +
                    math.sin(2 * math.pi * 1500 * t) * 0.2)

            # Smooth envelope
            envelope = math.sin(math.pi * t / duration) * math.exp(-t * 15)

            sample = int(127 + 127 * click * envelope)
            samples.append(sample)

        sound_bytes = bytes(samples)
        return pygame.mixer.Sound(sound_bytes)

    def _create_error_buzz(self):
        """Create a subtle error sound."""
        sample_rate = 44100
        duration = 0.15
        num_samples = int(sample_rate * duration)

        import math

        samples = []
        for i in range(num_samples):
            t = i / sample_rate
            # Low frequency buzz
            buzz = math.sin(2 * math.pi * 200 * t) * 0.3
            # Add some harmonic content
            buzz += math.sin(2 * math.pi * 400 * t) * 0.1

            # Quick attack, sustained then fade
            if t < 0.05:
                envelope = t / 0.05  # Attack
            else:
                envelope = math.exp(-(t - 0.05) * 8)  # Decay

            sample = int(127 + 127 * buzz * envelope)
            samples.append(sample)

        sound_bytes = bytes(samples)
        return pygame.mixer.Sound(sound_bytes)

    def _create_success_melody(self):
        """Create a pleasant success melody."""
        sample_rate = 44100
        duration = 0.8
        num_samples = int(sample_rate * duration)

        import math

        samples = []
        # Notes: C5, E5, G5, C6
        notes = [
            (523.25, 0.0, 0.2),   # C5
            (659.25, 0.2, 0.4),   # E5
            (783.99, 0.4, 0.6),   # G5
            (1046.50, 0.6, 0.8)   # C6
        ]

        for i in range(num_samples):
            t = i / sample_rate
            sample_value = 0

            for freq, start, end in notes:
                if start <= t < end:
                    # Smooth transition between notes
                    note_progress = (t - start) / (end - start)
                    envelope = math.sin(math.pi * note_progress)  # Smooth envelope

                    # Add some vibrato for richness
                    vibrato = math.sin(2 * math.pi * 5 * t) * 0.02
                    wave = math.sin(2 * math.pi * freq * (1 + vibrato) * t)

                    sample_value += wave * envelope * 0.3

            # Overall fade
            fade = 1.0 - (t / duration) ** 2
            sample = int(127 + 127 * sample_value * fade)
            samples.append(sample)

        sound_bytes = bytes(samples)
        return pygame.mixer.Sound(sound_bytes)

    def play_correct(self):
        """Play sound for correct keystroke."""
        if self.enabled:
            audio_logger.debug("Playing correct keystroke sound")
            threading.Thread(target=self._play_sound, args=(self.correct_sound,), daemon=True).start()
        else:
            audio_logger.debug("Audio disabled - skipping correct sound")

    def play_incorrect(self):
        """Play sound for incorrect keystroke."""
        if self.enabled:
            audio_logger.debug("Playing incorrect keystroke sound")
            threading.Thread(target=self._play_sound, args=(self.incorrect_sound,), daemon=True).start()
        else:
            audio_logger.debug("Audio disabled - skipping incorrect sound")

    def play_key_press(self):
        """Play sound for any key press with timing control."""
        if self.enabled:
            current_time = time.time()
            if current_time - self.last_key_press_time >= self.min_key_press_interval:
                self.last_key_press_time = current_time
                audio_logger.debug("Playing key press sound")
                threading.Thread(target=self._play_sound, args=(self.key_press_sound,), daemon=True).start()
        else:
            audio_logger.debug("Audio disabled - skipping key press sound")

    def play_completion(self):
        """Play sound for lesson completion."""
        if self.enabled:
            audio_logger.info("Playing lesson completion sound")
            threading.Thread(target=self._play_sound, args=(self.completion_sound,), daemon=True).start()
        else:
            audio_logger.debug("Audio disabled - skipping completion sound")

    def _play_sound(self, sound):
        """Play a sound in a separate thread."""
        try:
            # Adjust volume based on sound type
            if sound == self.key_press_sound:
                sound.set_volume(self.volume * 0.6)  # Slightly quieter for key presses
            else:
                sound.set_volume(self.volume)
            sound.play()
        except Exception as e:
            audio_logger.error(f"Audio playback error: {e}")

    def set_enabled(self, enabled):
        """Enable or disable audio feedback."""
        self.enabled = enabled
        audio_logger.info(f"Audio feedback {'enabled' if enabled else 'disabled'}")

    def set_volume(self, volume):
        """Set audio volume (0.0 to 1.0)."""
        self.volume = max(0.0, min(1.0, volume))
        audio_logger.debug(f"Audio volume set to {self.volume}")

    def cleanup(self):
        """Clean up audio resources."""
        audio_logger.info("Cleaning up audio resources")
        try:
            # Clear sound cache if it exists
            if hasattr(self, '_sound_cache'):
                self._sound_cache.clear()
                audio_logger.debug("Sound cache cleared")

            if self.enabled:
                pygame.mixer.quit()
                audio_logger.debug("Pygame mixer quit successfully")
        except Exception as e:
            audio_logger.error(f"Error during audio cleanup: {e}")

    def clear_cache(self):
        """Clear the sound cache to free memory."""
        audio_logger.debug("Clearing audio cache")
        self._sound_cache.clear()