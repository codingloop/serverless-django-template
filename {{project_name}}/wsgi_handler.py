import sys
from io import BytesIO
from urllib.parse import unquote

# Import your Django WSGI app
from ${project_name}.wsgi import application

def lambda_handler(event, context):
    # Adapt API Gateway event to WSGI environ dict
    environ = create_environ(event)

    # Capture response from WSGI app
    response_body = BytesIO()
    status = []
    headers = []

    def start_response(status_line, response_headers):
        status.append(status_line)
        headers.extend(response_headers)
        return response_body.write

    result = application(environ, start_response)
    try:
        for data in result:
            response_body.write(data)
    finally:
        if hasattr(result, 'close'):
            result.close()

    response_body.seek(0)
    body_bytes = response_body.read()

    # Format API Gateway response
    status_code = int(status[0].split(' ')[0])
    response_headers = {k: v for k, v in headers}

    # Detect binary content-type to base64 encode if needed
    is_base64_encoded = False
    content_type = response_headers.get('Content-Type', '')
    if content_type.startswith('application/octet-stream') or 'image/' in content_type:
        import base64
        body = base64.b64encode(body_bytes).decode('utf-8')
        is_base64_encoded = True
    else:
        body = body_bytes.decode('utf-8')

    return {
        'statusCode': status_code,
        'headers': response_headers,
        'body': body,
        'isBase64Encoded': is_base64_encoded,
    }


def create_environ(event):
    """Create WSGI environ dict from API Gateway proxy event"""
    headers = event.get('headers') or {}
    path = event['path']
    method = event['httpMethod']
    query = event.get('queryStringParameters') or {}

    environ = {
        'REQUEST_METHOD': method,
        'SCRIPT_NAME': '',
        'PATH_INFO': unquote(path),
        'QUERY_STRING': '&'.join(f'{k}={v}' for k, v in query.items()),
        'SERVER_NAME': headers.get('Host', 'lambda'),
        'SERVER_PORT': headers.get('X-Forwarded-Port', '80'),
        'SERVER_PROTOCOL': 'HTTP/1.1',
        'wsgi.version': (1, 0),
        'wsgi.url_scheme': headers.get('X-Forwarded-Proto', 'http'),
        'wsgi.input': BytesIO(event.get('body', '').encode('utf-8') if event.get('body') else b''),
        'wsgi.errors': sys.stderr,
        'wsgi.multithread': False,
        'wsgi.multiprocess': False,
        'wsgi.run_once': False,
    }

    # Add headers as HTTP_*
    for key, value in headers.items():
        key = key.upper().replace('-', '_')
        if key not in ('CONTENT_TYPE', 'CONTENT_LENGTH'):
            key = f'HTTP_{key}'
        environ[key] = value

    # Content-Length and Content-Type
    if 'Content-Type' in headers:
        environ['CONTENT_TYPE'] = headers['Content-Type']
    if 'Content-Length' in headers:
        environ['CONTENT_LENGTH'] = headers['Content-Length']

    return environ
