"""FFmpeg tools tests for moviepy."""

import os
import shutil
import subprocess

import pytest

from moviepy.config import FFMPEG_BINARY
from moviepy.video.io.ffmpeg_tools import (
    ffmpeg_extract_subclip,
    ffmpeg_merge_video_audio,
    ffmpeg_resize,
    ffmpeg_stabilize_video,
    ffmpeg_version,
)
from moviepy.video.io.VideoFileClip import VideoFileClip


def test_ffmpeg_extract_subclip(util):
    extract_subclip_tempdir = os.path.join(
        util.TMP_DIR, "moviepy_ffmpeg_extract_subclip"
    )
    if os.path.isdir(extract_subclip_tempdir):
        shutil.rmtree(extract_subclip_tempdir)
    os.mkdir(extract_subclip_tempdir)

    inputfile = os.path.join(extract_subclip_tempdir, "fire2.mp4")
    shutil.copyfile("media/fire2.mp4", inputfile)

    # default name
    expected_outputfile = os.path.join(extract_subclip_tempdir, "fire2SUB300_500.mp4")
    ffmpeg_extract_subclip(inputfile, 0.3, "00:00:00,5", logger=None)
    assert os.path.isfile(expected_outputfile)

    # custom name
    expected_outputfile = os.path.join(extract_subclip_tempdir, "foo.mp4")
    ffmpeg_extract_subclip(
        inputfile, 0.3, "00:00:00,5", outputfile=expected_outputfile, logger=None
    )
    assert os.path.isfile(expected_outputfile)

    # assert subclip duration
    clip = VideoFileClip(expected_outputfile)
    assert 0.18 <= clip.duration <= 0.22  # not accurate

    if os.path.isdir(extract_subclip_tempdir):
        try:
            shutil.rmtree(extract_subclip_tempdir)
        except PermissionError:
            pass


def test_ffmpeg_resize(util):
    outputfile = os.path.join(util.TMP_DIR, "moviepy_ffmpeg_resize.mp4")
    if os.path.isfile(outputfile):
        os.remove(outputfile)

    expected_size = (30, 30)

    ffmpeg_resize("media/bitmap.mp4", outputfile, expected_size, logger=None)
    assert os.path.isfile(outputfile)

    # overwrite file on old version of ffmpeg
    if int(ffmpeg_version()[1].split(".")[0]) < 7:
        with pytest.raises(OSError):
            ffmpeg_resize("media/bitmap.mp4", outputfile, expected_size, logger=None)

    clip = VideoFileClip(outputfile)
    assert clip.size[0] == expected_size[0]
    assert clip.size[1] == expected_size[1]

    if os.path.isfile(outputfile):
        try:
            os.remove(outputfile)
        except PermissionError:
            pass


def test_ffmpeg_stabilize_video(util):
    stabilize_video_tempdir = os.path.join(util.TMP_DIR, "moviepy_ffmpeg_stabilize")
    if os.path.isdir(stabilize_video_tempdir):
        shutil.rmtree(stabilize_video_tempdir)
    os.mkdir(stabilize_video_tempdir)

    # no output file
    ffmpeg_stabilize_video(
        "media/bitmap.mp4",
        output_dir=stabilize_video_tempdir,
        logger=None,
    )

    expected_filepath = os.path.join(stabilize_video_tempdir, "bitmap_stabilized.mp4")
    assert os.path.isfile(expected_filepath)

    # with output file
    ffmpeg_stabilize_video(
        "media/bitmap.mp4",
        output_dir=stabilize_video_tempdir,
        outputfile="foo.mp4",
        logger=None,
    )
    expected_filepath = os.path.join(stabilize_video_tempdir, "foo.mp4")
    assert os.path.isfile(expected_filepath)

    # don't overwrite file on old version of ffmpeg
    if int(ffmpeg_version()[1].split(".")[0]) < 7:
        with pytest.raises(OSError):
            ffmpeg_stabilize_video(
                "media/bitmap.mp4",
                output_dir=stabilize_video_tempdir,
                outputfile="foo.mp4",
                overwrite_file=False,
                logger=None,
            )

    if os.path.isdir(stabilize_video_tempdir):
        try:
            shutil.rmtree(stabilize_video_tempdir)
        except PermissionError:
            pass


@pytest.mark.parametrize(
    "videofile_has_audio,audiofile_has_video",
    [(False, False), (True, False), (False, True), (True, True)],
)
def test_ffmpeg_merge_video_audio(tmp_path, videofile_has_audio, audiofile_has_video):
    videofile = str(tmp_path / "videofile.mkv")
    audiofile = str(tmp_path / "audiofile.mkv")
    output = str(tmp_path / "output.mkv")

    video_command = [
        FFMPEG_BINARY,
        "-y",
        "-f",
        "lavfi",
        "-i",
        "color=c=black:s=16x16:r=1:d=0.2",
    ]
    if videofile_has_audio:
        video_command += [
            "-f",
            "lavfi",
            "-i",
            "sine=frequency=880:sample_rate=8000:d=0.2",
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-ac",
            "2",
            "-c:a",
            "pcm_s16le",
        ]
    video_command += ["-c:v", "mpeg4", videofile]

    audio_command = [
        FFMPEG_BINARY,
        "-y",
        "-f",
        "lavfi",
        "-i",
        "sine=frequency=440:sample_rate=8000:d=0.2",
    ]
    if audiofile_has_video:
        audio_command += [
            "-f",
            "lavfi",
            "-i",
            "color=c=white:s=64x64:r=1:d=0.2",
            "-map",
            "0:a",
            "-map",
            "1:v",
            "-c:v",
            "mpeg4",
        ]
    audio_command += ["-ac", "1", "-c:a", "pcm_s16le", audiofile]

    for command in (video_command, audio_command):
        subprocess.run(command, check=True, capture_output=True, text=True)

    ffmpeg_merge_video_audio(videofile, audiofile, output, logger=None)

    probe = subprocess.run(
        [FFMPEG_BINARY, "-i", output],
        check=False,
        capture_output=True,
        text=True,
    )
    assert "16x16" in probe.stderr
    assert "pcm_s16le" in probe.stderr
    assert "mono" in probe.stderr


if __name__ == "__main__":
    pytest.main()
