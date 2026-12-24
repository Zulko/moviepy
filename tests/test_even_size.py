"""Tests for the EvenSize video effect."""

import pytest

from moviepy import ColorClip, vfx


@pytest.mark.parametrize("size", [(101, 51), (101, 50), (100, 51), (100, 50)])
def test_even_size_with_mask(size):
    """EvenSize crops both the frame and the 2D mask to even dimensions."""
    clip = ColorClip(size, color=(1, 2, 3), duration=1).with_mask()
    result = clip.with_effects([vfx.EvenSize()])

    width, height = (side - side % 2 for side in size)
    assert result.get_frame(0).shape == (height, width, 3)
    assert result.mask.get_frame(0).shape == (height, width)
