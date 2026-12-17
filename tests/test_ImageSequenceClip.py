"""Image sequencing clip tests meant to be run with pytest."""

import os

import numpy as np
import pytest

from moviepy.video.io.ImageSequenceClip import ImageSequenceClip


def test_1(util):
    images = []
    durations = []

    for i in range(5):
        durations.append(i)
        images.append("media/python_logo.png")
        durations.append(i)
        images.append("media/python_logo_upside_down.png")

    with ImageSequenceClip(images, durations=durations) as clip:
        assert clip.duration == sum(durations)
        clip.write_videofile(
            os.path.join(util.TMP_DIR, "ImageSequenceClip1.mp4"), fps=30, logger=None
        )


def test_2():
    images = []
    durations = []

    durations.append(1)
    images.append("media/python_logo.png")
    durations.append(2)
    images.append("media/matplotlib_demo1.png")

    # images are not the same size..
    with pytest.raises(Exception):
        ImageSequenceClip(images, durations=durations).close()


if __name__ == "__main__":
    pytest.main()


def test_last_frame_not_dropped_by_floating_point():
    # 25 frames at 12 fps: duration * fps is 24.999999999999996 in
    # floating point, which used to truncate to 24 frames and drop
    # the last image.
    frames = [np.full((4, 4, 3), i, dtype=np.uint8) for i in range(25)]
    with ImageSequenceClip(frames, fps=12) as clip:
        assert clip.duration == 25 / 12
        assert clip.n_frames == 25
        yielded = list(clip.iter_frames(fps=12, logger=None))
        assert len(yielded) == 25
        assert yielded[-1][0, 0, 0] == 24
