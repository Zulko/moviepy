from dataclasses import dataclass

import numpy as np

from moviepy.Clip import Clip
from moviepy.decorators import audio_video_effect
from moviepy.Effect import Effect
from moviepy.tools import convert_to_seconds


@dataclass
class AudioFadeIn(Effect):
    """Return an audio (or video) clip that is first mute, then the
    sound arrives progressively over ``duration`` seconds.

    Parameters
    ----------

    duration : float
        How long does it take for the sound to return to its normal level.

    Examples
    --------

    .. code:: python

        clip = VideoFileClip("media/chaplin.mp4")
        clip.with_effects([afx.AudioFadeIn("00:00:06")])
    """

    duration: float

    def __post_init__(self):
        self.duration = convert_to_seconds(self.duration)

    @audio_video_effect
    def apply(self, clip: Clip) -> Clip:
        """Apply the effect to the clip."""
        if clip.duration is None:
            raise ValueError("Attribute 'duration' not set")

        def fade(get_frame, t):
            samples = get_frame(t)
            factor = np.minimum(t / self.duration, 1)
            # Mono samples can be flat or have a channel axis. Align the fade
            # with the time axis so (n, 1) samples never expand to (n, n).
            if factor.ndim == 1 and np.ndim(samples) == 2:
                factor = factor[:, np.newaxis]
            return np.multiply(samples, factor)

        return clip.transform(fade)
