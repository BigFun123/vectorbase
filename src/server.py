print("-------------------------- VECTRIX SERVER CONFIG START --------------------------")
print("-------------------------   VECTRIX SERVER - K LILJE  ---------------------------")

# Vectrix is a database engine for AI vectors

import socket
import json
import os
import sys
import psutil
import face_recognition_models

# override the default model locations to use the bundled models
def resource_path(relative_path):
    if hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.abspath(relative_path)

face_recognition_models.pose_predictor_model_location = lambda: resource_path("../models/shape_predictor_68_face_landmarks.dat")
face_recognition_models.pose_predictor_five_point_model_location = lambda: resource_path("../models/shape_predictor_5_face_landmarks.dat")
face_recognition_models.face_recognition_model_location = lambda: resource_path("../models/dlib_face_recognition_resnet_model_v1.dat")
face_recognition_models.cnn_face_detector_model_location = lambda: resource_path("../models/mmod_human_face_detector.dat")

import face_recognition

import numpy as np
import base64
from PIL import Image
from io import BytesIO
import time
import tools
import llm

config = json.load(open("../config.json", "r"))
print(f"[DEBUG] Loaded config: {config}")


MODEL_DIR = "../models"
VECTORS_DIR = "../data/vectors"
FACES_DIR = "../data/faces"
HOST = config.get("HOST", "localhost")
PORT = config.get("PORT", 9001)
MATCH_THRESHOLD = 0.80
MAX_RESULTS = config.get("MAX_RESULTS", 5)
RETURN_ENCODING = False
RETURN_URL = True

CHUNKSIZE = 4096  # bytes

# print(dir(face_recognition_models)) # uncomment to see available models
print("68-point shape predictor:", face_recognition_models.pose_predictor_model_location())
print("5-point shape predictor:", face_recognition_models.pose_predictor_five_point_model_location())
print("Face recognition model:", face_recognition_models.face_recognition_model_location())
print("CNN face detector:", face_recognition_models.cnn_face_detector_model_location())
print("----------------------------- VECTRIX SERVER -----------------------------")

def load_vectors():
    vectors = []
    # print current working directory for debugging
    print(f"[DEBUG] Current working directory: {os.getcwd()}")
    print(f"[DEBUG] Loading vectors from {VECTORS_DIR}")
    
    for file in os.listdir(VECTORS_DIR):
        if file.endswith(".json"):
            with open(os.path.join(VECTORS_DIR, file), "r") as f:
                data = json.load(f)
                vectors.append({
                    "id": file.replace(".json", ""),
                    "encoding": np.array(data["encoding"]),
                    "image_url": data.get("image_url"),
                    "name": data.get("name")
                })
    return vectors
    
    
# loads an image from a file path and returns its face encoding    
def get_image_path(path):
    if not os.path.exists(path):
        raise FileNotFoundError(f"Image file not found: {path}")
    
    img = face_recognition.load_image_file(path)
    encodings = face_recognition.face_encodings(img)
    if not encodings:
        raise ValueError("No face found in the image")
    
    return encodings[0]   

def process_info():
    memoryavailable = psutil.virtual_memory().available
    return {
        "HOST": HOST,
        "PORT": PORT,
        "vectors_count": len(database),
        "MODEL_DIR": MODEL_DIR,
        "VECTORS_DIR": VECTORS_DIR,
        "FACES_DIR": FACES_DIR,
        "MAX_RESULTS": MAX_RESULTS,
        "MATCH_THRESHOLD": MATCH_THRESHOLD,
        "memory_available": memoryavailable,       
    } 

def process_ping():
    time_stamp = int(time.time())
    return {"status": "pong", "message": "Server is running", "timestamp": time_stamp}

def process_reset():
    global database
    database = load_vectors()
    return {"status": "ok", "message": "Database reset"}

def process_img_path(query):
    img = get_image_path(query["image_path"])
    return img

def process_img_base64(query):
    image_data = base64.b64decode(query["image_base64"])
    img = face_recognition.load_image_file(BytesIO(image_data))
    encodings = face_recognition.face_encodings(img)
    if not encodings:
        raise ValueError("No face found in the image")
    
    return encodings[0]

def process_llm(query):
    
    prompt = query["prompt"]
    # if there is a max_length, use it
    max_length = query.get("max_length", 512)
    temperature = query.get("temperature", 0.7)
    print(f"[DEBUG] Processing LLM query: {prompt}")
    responseRawTex = llm.generate_text(prompt, max_length=max_length, temperature=temperature)
    
    if not responseRawTex:
        responseRawTex = "."
    
    # add raw text to response json object
    response = {
        "response": responseRawTex,
        "prompt": prompt,
        "time": time.time(),
        "max_length": max_length,
        "temperature": temperature
    }
    
    return response  # Assuming LLM returns an encoding

def find_matches(query, input_encoding, top_n=MAX_RESULTS):
    results = []
    for entry in database:
        dist = np.linalg.norm(input_encoding - entry["encoding"])
        prob = tools.distance_to_probability(dist)
        if prob >= MATCH_THRESHOLD:
            result = {
                "id": entry["id"],
                "distance": round(float(dist), 4),
                "probability": round(float(prob), 4),
                "name": entry.get("name"),
                "image_url": entry.get("image_url")
            }
            
            if RETURN_URL and entry.get("image_url"):
                result["image_url"] = entry["image_url"]
            if RETURN_ENCODING:
                result["encoding"] = entry["encoding"].tolist()

            if query.get("return_img", False):
                face_path = os.path.join(FACES_DIR, f"{entry['id']}.jpg")
                if os.path.exists(face_path):
                    result["image_base64"] = tools.encode_image_as_base64(face_path)

            results.append(result)

    results.sort(key=lambda x: x["distance"])
    return {"matches": results[:top_n]}

def process_query(query):
    try:
        if query["task"] == "status":
            return process_info()
        if query["task"] == "ping":
            return process_ping()
        elif query["task"] == "reset":            
            return process_reset()
        elif query["task"] == "image_path":
            encoding = process_img_path(query)
            top_n = query.get("top_n", MAX_RESULTS)
            input_encoding = encoding
            return find_matches(query, input_encoding, top_n=top_n)
        elif query["task"] == "image_base64":
            encoding = process_img_base64(query)        
            top_n = query.get("top_n", MAX_RESULTS)
            input_encoding = encoding
            return find_matches(query, input_encoding, top_n=top_n)
        elif query["task"] == "text":
            encoding = process_llm(query)
            return encoding  # Assuming LLM returns an encoding
        else:
            return {"error": "Unknown task"}
        
    
    except Exception as e:
        print(f"[process_query Error] {e}")
        return {"error": str(e)}
    

def handle_client(client_socket):
    try:
        print("[Server] Handling new client...")
        buffer = b""
        while True:
            chunk = client_socket.recv(CHUNKSIZE)
            if not chunk:
                break
            buffer += chunk
            #print(f"[Server] Received {len(chunk)} bytes (total: {len(buffer)})")

        print("[Server] Finished receiving, decoding JSON...")
        request_str = buffer.decode("utf-8")
        request = json.loads(request_str)        
        response = process_query(request)

    except Exception as e:
        print(f"[Server Error] {e}")
        response = {"error": str(e)}

    try:
        response_data = json.dumps(response).encode("utf-8")
        print(f"[Server] Sending {len(response_data)} bytes")
        client_socket.sendall(response_data)
        print("[Server] Response sent")
    except Exception as e:
        print(f"[Server Send Error] {e}")
    finally:
        time.sleep(0.1)  # slight pause to let OS flush buffers
        client_socket.close()
        print("[Server] Connection closed")


def start_server():
    global database
    print(f"[Server] Listening on {HOST}:{PORT} ...")
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((HOST, PORT))
    server.listen(5)
    server.settimeout(1.0)  # seconds
    database = load_vectors()   
    print("[Server] Ready to serve")

    try:
        while True:
            try:
                client, addr = server.accept()
                print(f"[Connection] {addr}")
                handle_client(client)
            except socket.timeout:
                continue
    except KeyboardInterrupt:
        print("\n[Server] Shutting down gracefully...")
    finally:
        server.close()

if __name__ == "__main__":
    start_server()
