import socket
import base64
import json
from pathlib import Path
import vectrix

SERVER_HOST = 'localhost'
SERVER_PORT = 9001
IMAGE_PATH = './face.jpg'

# Directory for results
MATCH_DIR = Path("results")
MATCH_DIR.mkdir(exist_ok=True)

def main():
    print("[CLIENT] Starting face search client...")

    # Load and encode image
    with open(IMAGE_PATH, "rb") as f:
        image_data = f.read()
    image_b64 = base64.b64encode(image_data).decode("utf-8")
    print(f"[DEBUG] Image encoded, length: {len(image_b64)} characters")
    
    # create a request to inspect the image_b64 data and return a match
    request = vectrix.create_request(image_b64)    

    # Send to server
    try:        
        response = vectrix.sendQuery(SERVER_HOST, SERVER_PORT, request)
        print(f"[CLIENT] Response received: {response}")            
        # Save first match
        match = response["matches"][0]
        match_id = match.get("id", "match")
        
        # File paths
        image_file = MATCH_DIR / f"matched_{match_id}.jpg"
        json_file = MATCH_DIR / f"matched_{match_id}.json"
        
        
        print(f"[CLIENT] Top match: ID = {match_id}, Probability = {match.get('probability')}")
        
        image_b64 = match.get("image_base64")
        if image_b64:
            image_bytes = base64.b64decode(image_b64)        
            with open(image_file, "wb") as f:
                f.write(image_bytes)
            print(f"[CLIENT] Saved match image to {image_file}")

        # Save JSON match data
        with open(json_file, "w", encoding="utf-8") as f:
            json.dump(match, f, indent=2)
        print(f"[CLIENT] Saved match metadata to {json_file}")
        #  print(f"[CLIENT] Sending request to server (attempt {i+1})...")
        # vectrix.sendQueryNoReturn(SERVER_HOST, SERVER_PORT, request)
        # print("[CLIENT] Request sent, waiting for response...")
        # sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        # sock.connect((SERVER_HOST, SERVER_PORT))
        # sock.sendall(request)
        # sock.shutdown(socket.SHUT_WR)
        print("[CLIENT] Request sent to server")
    except Exception as e:
        print(f"[CLIENT ERROR] Failed to send request: {e}")
        return        

    # # Receive response
    # response_data = b""
    # while True:
    #     part = sock.recv(4096)
    #     if not part:
    #         break
    #     response_data += part

    # sock.close()
    # print("[CLIENT] Response received")

    #response = json.loads(response_data.decode("utf-8"))

    # if not response.get("matches"):
    #     print("[CLIENT] No matches found.")
    #     return
    

if __name__ == "__main__":
    main()
