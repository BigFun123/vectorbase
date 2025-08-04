import socket
import json

sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock.connect(("localhost", 9001))

request = {
    "image_path": "./search/face.jpg",
    "top_n": 3
}
sock.send(json.dumps(request).encode("utf-8"))

data = sock.recv(10_000_000)
response = json.loads(data.decode("utf-8"))

print(json.dumps(response, indent=2))
sock.close()