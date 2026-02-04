import http
import json
import logging
import urllib
from html import escape
from urllib.parse import parse_qs

from database import (get_images_metadata,
                      get_image_metadata,
                      delete_metadata,
                      delete_metadata_by_id,
                      get_images_count,
                      save_metadata)
from utils import save_file, validate_image, generate_unique_name, delete_file

logger = logging.getLogger(__name__)


class RequestHandler(http.server.BaseHTTPRequestHandler):
    server_version = "ImageHost/0.1"

    def do_GET(self):
        """Handle GET requests."""
        parsed_path = urllib.parse.urlparse(self.path)
        logger.info(f"GET request, path = {parsed_path}")

        page = int(parse_qs(parsed_path.query).get('page', [1])[0])
        page_size = int(parse_qs(parsed_path.query).get('page_size', [10])[0])
        logger.info(f'page, page_size: {page}, {page_size}')

        if parsed_path.path == "/images-list":
            self.send_html(self.build_images_list_page(page, page_size))
        elif parsed_path.path == "/get_images/":
            images = get_images_metadata(page, page_size)
            images = [
                {
                    'id': i[0],
                    'filename': i[1],
                    'original_filename': i[2],
                    'size': i[3],
                    'date': i[4].strftime("%Y-%m-%d %H:%M:%S"),
                    'type': i[5]
                }
                for i in images
            ]

            self.send_json(images)
        elif parsed_path.path.startswith("/images/"):
            filename = parsed_path.path.split("/")[2]
            try:
                data = get_image_metadata(filename)
                self.send_json(data)
            except Exception as e:
                self.send_json({"error": str(e)}, 404)
        elif parsed_path.path.startswith("/delete/"):
            image_id = parsed_path.path.split("/")[2]
            try:
                filename = delete_metadata_by_id(int(image_id))
                delete_file(filename)
                query_params = parse_qs(parsed_path.query)
                redirect_page = query_params.get('page', [1])[0]
                redirect_size = query_params.get('page_size', [10])[0]
                self.send_redirect(f"/images-list?page={redirect_page}&page_size={redirect_size}")
            except Exception as e:
                self.send_json({"error": str(e)}, 404)
        else:
            self.send_json({"error": "Not found"}, 404)

    def do_POST(self):
        """Handle POST requests."""
        parsed_path = urllib.parse.urlparse(self.path)
        logger.info(f"POST request, path = {parsed_path.path}")

        if parsed_path.path == '/upload':
            content_length = int(self.headers.get('Content-Length', 0))
            if content_length == 0:
                return self.send_json({'error': 'No file uploaded'}, 400)

            filename = self.headers.get('X-Filename', '')
            if not filename:
                return self.send_json({'error': 'Set the filename in X-Filename header'}, 400)
            *filename, ext = filename.split('.')
            filename = '.'.join(filename)
            post_data = self.rfile.read(content_length)

            try:
                validate_image(post_data, ext)
            except Exception as e:
                return self.send_json({'error': str(e)}, 400)

            unique_name = f'{generate_unique_name(filename)}.{ext}'
            save_metadata(unique_name, f'{filename}.{ext}', content_length, ext)
            save_file(unique_name, post_data)

            return self.send_json({'result': 'success', 'url': f'http://localhost/images/{unique_name}'}, 201)
        else:
            return self.send_json({"error": "Not found"}, 404)

    def do_DELETE(self):
        """Handle DELETE requests."""
        parsed_path = urllib.parse.urlparse(self.path)
        logger.info(f"DELETE request, path = {parsed_path.path}")

        if self.path.startswith("/delete_image/"):
            filename = parsed_path.path.split("/")[2]
            try:
                delete_metadata(filename)
                delete_file(filename)
                self.send_json({}, 204)
            except Exception as e:
                self.send_json({"error": str(e)}, 404)
        else:
            self.send_json({"error": "Not found"}, 404)

    def build_images_list_page(self, page: int, page_size: int) -> str:
        images = get_images_metadata(page, page_size)
        total_count = get_images_count()
        has_prev = page > 1
        has_next = page * page_size < total_count

        rows = ""
        for image in images:
            image_id = image[0]
            filename = escape(image[1])
            original_name = escape(image[2])
            size_kb = f"{image[3] / 1024:.1f}"
            upload_time = image[4].strftime("%Y-%m-%d %H:%M:%S")
            file_type = escape(image[5])
            rows += (
                "<tr>"
                f"<td><a href=\"/images/{filename}\">{filename}</a></td>"
                f"<td>{original_name}</td>"
                f"<td>{size_kb}</td>"
                f"<td>{upload_time}</td>"
                f"<td>{file_type}</td>"
                f"<td><a class=\"delete-btn\" href=\"/delete/{image_id}?page={page}&page_size={page_size}\">Удалить</a></td>"
                "</tr>"
            )

        if not rows:
            rows = "<tr><td colspan=\"6\" class=\"empty\">Нет загруженных изображений</td></tr>"

        prev_class = "disabled" if not has_prev else ""
        next_class = "disabled" if not has_next else ""
        prev_link = f"/images-list?page={page - 1}&page_size={page_size}" if has_prev else "#"
        next_link = f"/images-list?page={page + 1}&page_size={page_size}" if has_next else "#"

        return f"""
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Список изображений</title>
    <style>
        body {{
            font-family: "Inter", Arial, sans-serif;
            background-color: #f2f5ff;
            color: #1c1c1c;
            margin: 0;
            padding: 32px;
        }}
        h1 {{
            text-align: center;
            margin-bottom: 24px;
        }}
        table {{
            width: 100%;
            max-width: 960px;
            margin: 0 auto;
            border-collapse: collapse;
            background: #ffffff;
            border-radius: 12px;
            overflow: hidden;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.08);
        }}
        th, td {{
            padding: 14px 16px;
            border-bottom: 1px solid #e9edf7;
            text-align: left;
        }}
        th {{
            background-color: #f7f9ff;
            font-size: 14px;
            text-transform: uppercase;
            color: #6474a6;
        }}
        tr:last-child td {{
            border-bottom: none;
        }}
        a {{
            color: #0060ff;
            text-decoration: none;
        }}
        .delete-btn {{
            color: #ff4d4f;
            font-weight: 600;
        }}
        .pagination {{
            display: flex;
            justify-content: center;
            gap: 16px;
            margin-top: 24px;
        }}
        .pagination a {{
            padding: 10px 16px;
            border-radius: 8px;
            background-color: #0060ff;
            color: #ffffff;
            font-weight: 600;
        }}
        .pagination a.disabled {{
            pointer-events: none;
            background-color: #b9c8f2;
        }}
        .empty {{
            text-align: center;
            color: #8c96b3;
            padding: 32px 16px;
        }}
    </style>
</head>
<body>
    <h1>Список изображений</h1>
    <table>
        <thead>
            <tr>
                <th>Имя файла</th>
                <th>Оригинальное имя</th>
                <th>Размер (КБ)</th>
                <th>Дата загрузки</th>
                <th>Тип файла</th>
                <th>Действия</th>
            </tr>
        </thead>
        <tbody>
            {rows}
        </tbody>
    </table>
    <div class="pagination">
        <a class="{prev_class}" href="{prev_link}">Предыдущая страница</a>
        <a class="{next_class}" href="{next_link}">Следующая страница</a>
    </div>
</body>
</html>
"""

    def send_json(self, data: dict | list, status_code: int = 200):
        """Send JSON response."""
        logger.info(f"Sending JSON response: {data}")
        self.send_response(status_code)
        self.send_header("Content-type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode("utf-8"))

    def send_html(self, html: str, status_code: int = 200):
        logger.info("Sending HTML response.")
        self.send_response(status_code)
        self.send_header("Content-type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(html.encode("utf-8"))

    def send_redirect(self, location: str):
        logger.info(f"Redirecting to {location}.")
        self.send_response(302)
        self.send_header("Location", location)
        self.end_headers()
