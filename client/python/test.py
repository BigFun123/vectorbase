import socket
import json
import sys
import vectrix

HOST = "localhost"
PORT = 9001
CHUNKSIZE = 4096

# Read JSON input from command-line argument or stdin
def get_input_json():
    if len(sys.argv) > 1:
        return sys.argv[1].strip()
    elif not sys.stdin.isatty():
        return sys.stdin.read().strip()
    else:
        return None

param = get_input_json()

if param:
    try:
        data = json.loads(param)
        print(f"Task received: {data['task']}")
        payload = json.dumps(data).encode('utf-8')
        result = vectrix.sendQuery(HOST, PORT, payload)
        print(f"[CLIENT] Response: {result}")
    except json.JSONDecodeError as e:
        print(f"Invalid JSON input: {e}")        
else:
    print("No input provided")
