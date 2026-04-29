import urllib.request
import urllib.error
import mimetypes
import uuid
import os

url = "http://127.0.0.1:8000/ingest/csv"
file_path = "test/sample_data.csv"

boundary = uuid.uuid4().hex
headers = {'Content-Type': f'multipart/form-data; boundary={boundary}'}

# Construct multipart body
body = bytearray()
filename = os.path.basename(file_path)
mimetype = mimetypes.guess_type(filename)[0] or 'application/octet-stream'

body.extend(f'--{boundary}\r\n'.encode('utf-8'))
body.extend(f'Content-Disposition: form-data; name="file"; filename="{filename}"\r\n'.encode('utf-8'))
body.extend(f'Content-Type: {mimetype}\r\n\r\n'.encode('utf-8'))

with open(file_path, 'rb') as f:
    body.extend(f.read())

body.extend(f'\r\n--{boundary}--\r\n'.encode('utf-8'))

req = urllib.request.Request(url, data=body, headers=headers, method='POST')

try:
    with urllib.request.urlopen(req) as response:
        print(f"Status Code: {response.status}")
        print(f"Response: {response.read().decode('utf-8')}")
except urllib.error.HTTPError as e:
    print(f"HTTP Error: {e.code}")
    print(f"Error Body: {e.read().decode('utf-8')}")
except Exception as e:
    print(f"Connection Error: {e}")
