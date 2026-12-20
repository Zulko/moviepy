from moviepy import AudioFileClip

# Read an audio file or extract the soundtrack from a video.
with AudioFileClip("example.wav") as clip:
    # Choose a new, unused output filename.
    clip.write_audiofile("result.wav")
