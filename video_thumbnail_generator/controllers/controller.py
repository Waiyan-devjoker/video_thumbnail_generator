from odoo import _, http
from odoo.exceptions import ValidationError
from odoo.http import request
from odoo.tools.binary import BinaryBytes


class VideoThumbnailController(http.Controller):

    @http.route('/api/upload_video', type='http', auth='bearer', bearer_scope='rpc', methods=['POST'], csrf=False)
    def upload_video(self, **kwargs):
        if not request.env.user.has_group('base.group_user'):
            return request.make_json_response({'status': 'error', 'message': _('Internal users only.')}, status=403)

        upload = request.httprequest.files.get('video_file')
        name = request.httprequest.form.get('video_file_name')
        content = upload.read() if upload else None
        if not content or not name:
            return request.make_json_response({'status': 'error', 'message': _('Missing video file or name.')}, status=400)

        try:
            with request.env.cr.savepoint():
                video = request.env['channel.video'].create({
                    'name': name,
                    'video_file_name': name,
                    'video_file': BinaryBytes(content, filename=name),
                })
                video.action_generate_video_properties()
        except ValidationError as error:
            return request.make_json_response({'status': 'error', 'message': str(error)}, status=400)
        return 'Success'
