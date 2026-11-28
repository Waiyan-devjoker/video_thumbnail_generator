# video_thumbnail_generator
Video thumbnail generator

Install the Python packages `opencv-python` and `Pillow` in the Odoo environment.
Internal users can upload a video from the Channel Video form and click Generate.
For API uploads, send a multipart POST to `/api/upload_video` with file field
`video_file`, text field `video_file_name`, and an internal user’s RPC-scoped
`Authorization: Bearer <API_KEY>` header. Successful uploads return `Success`.
