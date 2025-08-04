import os
import json
import face_recognition
import numpy as np
from PIL import Image
import cv2

VECTORS_DIR = "./vectors"
FACES_DIR = "./faces"
SEARCH_IMAGE = "./search/face.jpg"
TOP_N = 1  # change this to show top N matches
MATCH_THRESHOLD = 0.80  # minimum probability to consider as a match

def distance_to_probability(dist, max_dist=0.6, min_dist=0.35):
    """
    Convert distance to a pseudo-probability (0–1) where:
    - distance <= min_dist → ~1.0
    - distance >= max_dist → ~0.0
    """
    if dist <= min_dist:
        return 1.0
    elif dist >= max_dist:
        return 0.0
    else:
        return 1.0 - ((dist - min_dist) / (max_dist - min_dist))

def load_vectors():
    vectors = []
    for filename in os.listdir(VECTORS_DIR):
        if filename.endswith(".json"):
            path = os.path.join(VECTORS_DIR, filename)
            with open(path, 'r') as f:
                data = json.load(f)
                vectors.append({
                    "id": filename.replace(".json", ""),
                    "encoding": np.array(data["encoding"]),
                    "image_url": data.get("image_url"),
                    "name": data.get("name"),
                })
    return vectors

def load_search_face():
    image = face_recognition.load_image_file(SEARCH_IMAGE)
    encodings = face_recognition.face_encodings(image)
    if not encodings:
        raise ValueError("No face found in search image.")
    return encodings[0]

def show_match_image(face_id):
    image_path = os.path.join(FACES_DIR, f"{face_id}.jpg")
    if os.path.exists(image_path):
        img = cv2.imread(image_path)
        if img is not None:
            cv2.imshow(f"Match: {face_id}", img)
            cv2.waitKey(0)
            cv2.destroyAllWindows()
    else:
        print(f"[Warning] Image not found for face ID: {face_id}")

def main():
    print("[Info] Loading known face vectors...")
    database = load_vectors()

    print("[Info] Encoding search face...")
    query_encoding = load_search_face()

    print("[Info] Comparing...")
    results = []
    for entry in database:
        distance = np.linalg.norm(query_encoding - entry["encoding"])
        results.append((distance, entry))

    results.sort(key=lambda x: x[0])
    best_matches = results[:TOP_N]

    print("\n🎯 Top Match(es):")
    for distance, match in best_matches:
        prob = distance_to_probability(distance)
        is_match = prob >= MATCH_THRESHOLD

        print(f"\nMatch ID: {match['id']}")
        print(f"Distance: {distance:.4f}")
        print(f"Probability: {prob * 100:.1f}%")
        print(f"Match: {'✅ Yes' if is_match else '❌ No'}")
        print(f"Name: {match.get('name', 'Unknown')}")
        print(f"Image URL: {match.get('image_url', 'N/A')}")

        if is_match:
            show_match_image(match["id"])
        else:
            print("[Info] Match probability below threshold — not showing image.")

if __name__ == "__main__":
    main()
