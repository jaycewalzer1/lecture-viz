import subprocess

import pytest
from PIL import Image

from lecviz.check import _sheet, extract_frame, extract_last_frame, probe_duration


@pytest.fixture
def video(tmp_path):
    """Half a second of red, then half a second of blue, so the last frame is identifiable."""
    path = tmp_path / "v.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=red:s=64x36:r=10:d=0.5", "-f", "lavfi", "-i", "color=blue:s=64x36:r=10:d=0.5",
                    "-filter_complex", "[0][1]concat=n=2", "-pix_fmt", "yuv420p", str(path)], check=True)
    return path


def test_last_frame_is_the_real_last_frame(video, tmp_path):
    dest = tmp_path / "last.png"
    extract_last_frame(video, dest)
    r, _, b = Image.open(dest).convert("RGB").getpixel((5, 5))
    assert b > r


def test_seek_past_end_raises_instead_of_keeping_the_old_file(video, tmp_path):
    dest = tmp_path / "f.png"
    extract_frame(video, 0.1, dest)
    with pytest.raises(RuntimeError):
        extract_frame(video, 50, dest)
    assert not dest.exists()


def test_sheet_has_requested_cells(video, tmp_path):
    dest = tmp_path / "sheet.png"
    _sheet(video, probe_duration(video), dest, 4)
    assert Image.open(dest).size == (3 * 640, 2 * 360)
