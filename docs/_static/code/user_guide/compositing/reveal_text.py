from moviepy import ColorClip, CompositeVideoClip, TextClip, vfx

text = TextClip(text="Hello", font_size=60, color="blue", duration=2)
panel = ColorClip(text.size, color=1.0, is_mask=True, duration=text.duration)
wipe = CompositeVideoClip(
    [panel.with_effects([vfx.SlideIn(1, "left")])],
    is_mask=True,
    bg_color=0.0,
)
revealed = text.with_mask(text.mask.with_effects([vfx.MasksAnd(wipe)]))
result = CompositeVideoClip([revealed], bg_color=(255, 255, 255))
