import json
import base64
import socket

def encode_image_to_base64(path):
    print(f"[DEBUG] Encoding image: {path}")
    if not os.path.exists(path):
        print(f"[ERROR] Image not found: {path}")
        return None
    with open(path, 'rb') as f:
        encoded = base64.b64encode(f.read()).decode('utf-8')
    print(f"[DEBUG] Image successfully encoded ({len(encoded)} characters)")
    return encoded


def create_request(image_b64):
    print("[DEBUG] Creating JSON request")
    request = {
        "task": "image_base64",
        "image_base64": image_b64,
        "top_n": 3
    }
    json_data = json.dumps(request).encode('utf-8')
    return json_data

def sendQueryNoReturn(host, port, queryBytes):
    # Send to server
    #queryBytes = json.dumps(queryObject).encode('utf-8')
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect((host, port))
        sock.sendall(queryBytes)
        sock.shutdown(socket.SHUT_WR)
        print("[CLIENT] Request sent to server")
    except Exception as e:
        print(f"[CLIENT ERROR] Failed to send request: {e}")
        return 
    
def sendQuery(host, port, queryBytes):
    #queryBytes = json.dumps(queryObject).encode('utf-8')
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect((host, port))
        sock.sendall(queryBytes)
        sock.shutdown(socket.SHUT_WR)  # We're done sending

        print("[CLIENT] Request sent to server, waiting for response...")

        # Read response from server
        buffer = b""
        while True:
            chunk = sock.recv(4096)
            if not chunk:
                break  # No more data
            buffer += chunk

        response_str = buffer.decode("utf-8")
        return json.loads(response_str)

    except Exception as e:
        print(f"[CLIENT ERROR] {e}")
        return None
    finally:
        sock.close()    