import math
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

import cv2
from PIL import Image

from odoo import _, fields, models
from odoo.exceptions import ValidationError
from odoo.tools.binary import BinaryBytes


class ChannelVideo(models.Model):
    _name = 'channel.video'
    _description = 'Channel Video'

    name = fields.Char(string='Name')
    video_file = fields.Binary(string='Video File')
    video_file_name = fields.Char(string='Video File Name')
    video_thumbnail = fields.Binary(string='Video Thumbnail')
    video_file_size = fields.Char(string='Video File Size')
    video_duration = fields.Char(string='Video Duration')

    def action_generate_video_properties(self):
        for record in self:
            if not record.video_file:
                continue

            video_data = record.video_file.content
            with TemporaryDirectory() as directory:
                path = Path(directory) / 'video.mp4'
                path.write_bytes(video_data)
                capture = cv2.VideoCapture(str(path))
                try:
                    if not capture.isOpened():
                        raise ValidationError(_('Could not open the video file.'))
                    fps = capture.get(cv2.CAP_PROP_FPS)
                    count = capture.get(cv2.CAP_PROP_FRAME_COUNT)
                    if fps <= 0 or count <= 0 or not math.isfinite(count / fps):
                        raise ValidationError(_('Could not determine the video duration.'))
                    duration = int(count / fps)
                    if count > fps:
                        capture.set(cv2.CAP_PROP_POS_MSEC, 1000)
                    success, frame = capture.read()
                    if not success:
                        capture.set(cv2.CAP_PROP_POS_FRAMES, 0)
                        success, frame = capture.read()
                    if not success:
                        raise ValidationError(_('Could not read a frame from the video.'))
                finally:
                    capture.release()

            image = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            height = max(1, int(700 * image.height / image.width))
            thumbnail = BytesIO()
            image.resize((700, height), Image.Resampling.LANCZOS).save(thumbnail, 'JPEG')
            record.write({
                'video_duration': f'{duration // 60}:{duration % 60:02d}',
                'video_file_size': f'{round(len(video_data) / (1024 * 1024), 2)} MB',
                'video_thumbnail': BinaryBytes(thumbnail.getvalue(), filename='thumbnail.jpg'),
            })
