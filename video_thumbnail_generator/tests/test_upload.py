import base64
from io import BytesIO
from pathlib import Path

from PIL import Image

from odoo.tests import HttpCase, tagged


@tagged('post_install', '-at_install')
class TestVideoUpload(HttpCase):

    def test_upload(self):
        user = self.env.ref('base.user_admin')
        key = self.env['res.users.apikeys'].with_user(user).sudo()._generate(None, 'upload test', False)
        headers = {'Authorization': f'Bearer {key}'}
        url = '/api/upload_video'
        video = (Path(__file__).parent / 'short.mp4').read_bytes()
        files = {'video_file': ('short.mp4', video, 'video/mp4')}
        data = {'video_file_name': 'short.mp4'}

        self.assertEqual(self.url_open(url, data=data, files=files).status_code, 401)
        response = self.url_open(url, data=data, files=files, headers=headers)
        self.assertEqual(response.text, 'Success')
        record = self.env['channel.video'].search([('name', '=', 'short.mp4')])
        record.ensure_one()
        self.assertEqual(record.video_duration, '0:00')
        self.assertEqual(record.video_file_size, f'{round(len(video) / (1024 * 1024), 2)} MB')
        with Image.open(BytesIO(base64.b64decode(record.video_thumbnail))) as image:
            self.assertEqual(image.format, 'JPEG')
            self.assertEqual(image.width, 700)

        response = self.url_open(url, data={'video_file_name': 'broken.mp4'},
                                 files={'video_file': ('broken.mp4', b'broken')}, headers=headers)
        self.assertEqual(response.status_code, 400)
        self.assertFalse(self.env['channel.video'].search_count([('name', '=', 'broken.mp4')]))
