import socket
import json
import base64
import os
import vectrix

SERVER_HOST = 'localhost'
SERVER_PORT = 9001
IMAGE_PATH = './face.jpg'

def send_request(sock, request_data):
    print("[DEBUG] Sending request to server...")
    try:
        sock.sendall(request_data.encode('utf-8'))
        sock.shutdown(socket.SHUT_WR)  # signal no more data will be sent
        print("[DEBUG] Request sent successfully")
    except Exception as e:
        print(f"[ERROR] Failed to send request: {e}")

def receive_response(sock):
    print("[DEBUG] Receiving response from server...")
    data = b""
    try:
        while True:
            part = sock.recv(4096)
            if not part:
                break
            data += part
            print(f"[DEBUG] Received {len(part)} bytes, total so far: {len(data)} bytes")
    except Exception as e:
        print(f"[ERROR] Error while receiving response: {e}")
        return None

    print("[DEBUG] Full response received")
    try:
        response = json.loads(data.decode('utf-8'))
        print("[DEBUG] Response JSON parsed successfully")
        return response
    except json.JSONDecodeError as e:
        print(f"[ERROR] Failed to parse JSON: {e}")
        print(f"[DEBUG] Raw response (truncated): {data[:200]}...")
        return None

def main():
    print("[CLIENT] Starting face search client...")
    image_b64 = vectrix.encode_image_to_base64(IMAGE_PATH)
    #image_b64 = base64.b64encode(b"hello").decode("utf-8")
    #response = {"matches": [{"id": "test", "distance": 0.3, "probability": 0.9}]}
    
    if not image_b64:
        return

    request_json = vectrix.create_request(image_b64)

    print(f"[CLIENT] Connecting to server {SERVER_HOST}:{SERVER_PORT}...")
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        try:
            sock.connect((SERVER_HOST, SERVER_PORT))
            print("[CLIENT] Connected to server")
        except Exception as e:
            print(f"[ERROR] Failed to connect to server: {e}")
            return
        
        sock.settimeout(60)

        send_request(sock, request_json)
        response = receive_response(sock)

        if response:
            print("[CLIENT] Server response:")
            print(json.dumps(response, indent=2))
        else:
            print("[CLIENT] No valid response received")

if __name__ == "__main__":
    main()
