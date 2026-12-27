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


@pytest.mark.parametrize("kwargs", [{"fps": 4}, {"durations": [0.25, 0.0, 0.5, 1.25]}])
def test_frame_lookup_matches_existing_selection(kwargs):
    """Select the last image starting at or before the requested time."""
    images = [np.full((2, 2, 4), i, dtype=np.uint8) for i in range(4)]
    clip = ImageSequenceClip(images, **kwargs)
    times = [0, 0.125, 0.249, 0.25, 0.5, 0.75, clip.duration, clip.duration + 1]
    for t in times:
        index = max(i for i in range(len(images)) if clip.images_starts[i] <= t)
        np.testing.assert_array_equal(clip.get_frame(t), images[index][:, :, :3])
        np.testing.assert_array_equal(
            clip.mask.get_frame(t), images[index][:, :, 3] / 255.0
        )
    for t in (-1, float("nan")):
        with pytest.raises(ValueError):
            clip.get_frame(t)


def test_frame_lookup_nonmonotonic_durations():
    """Preserve selection for non-monotonic starts rather than bisecting them."""
    images = [np.full((2, 2, 3), i, dtype=np.uint8) for i in range(4)]
    clip = ImageSequenceClip(images, durations=[2, -1, 2, 1])
    for t in (0, 1, 1.5, 2, 3):
        index = max(i for i in range(len(images)) if clip.images_starts[i] <= t)
        np.testing.assert_array_equal(clip.get_frame(t), images[index])


def test_frame_lookup_does_not_scan_entire_sequence():
    """Random access in a long sequence needs logarithmically many lookups."""

    class CountingStarts(list):
        reads = 0

        def __getitem__(self, index):
            self.reads += 1
            return super().__getitem__(index)

    clip = ImageSequenceClip([np.zeros((2, 2, 3))] * 4096, fps=24)
    clip.images_starts = CountingStarts(clip.images_starts)
    assert clip._find_image_index(2048 / 24) == 2048
    assert clip.images_starts.reads <= 16


if __name__ == "__main__":
    pytest.main()
