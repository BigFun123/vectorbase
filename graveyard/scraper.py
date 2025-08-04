import os
import uuid
import json
import requests
from bs4 import BeautifulSoup
from PIL import Image
from io import BytesIO
import face_recognition
from urllib.parse import urljoin, urlparse

# Output directories
os.makedirs("faces", exist_ok=True)
os.makedirs("vectors", exist_ok=True)

def is_valid_image(url):
    return url.lower().endswith(('.jpg', '.jpeg', '.png'))

def download_image(url):
    try:
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        return Image.open(BytesIO(response.content))
    except Exception as e:
        print(f"[Error] Could not download {url}: {e}")
        return None

def extract_faces(image, image_id):
    try:
        image_array = face_recognition.load_image_file(BytesIO(image.tobytes()))
        face_locations = face_recognition.face_locations(image_array)
        face_encodings = face_recognition.face_encodings(image_array, face_locations)

        for i, (location, encoding) in enumerate(zip(face_locations, face_encodings)):
            top, right, bottom, left = location
            face_image = image.crop((left, top, right, bottom))
            
            face_filename = f"faces/{image_id}_{i}.jpg"
            json_filename = f"vectors/{image_id}_{i}.json"

            face_image.save(face_filename)
            with open(json_filename, 'w') as f:
                json.dump(encoding.tolist(), f)
            print(f"[Saved] Face {i} from {image_id}")

    except Exception as e:
        print(f"[Error] Failed to extract faces from image {image_id}: {e}")

def scrape_site(url, limit=20):
    print(f"[Start] Scraping {url}")
    visited_images = set()

    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/114.1 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        }
        response = requests.get(url, headers=headers, timeout=30)
        soup = BeautifulSoup(response.text, 'html.parser')

        img_tags = soup.find_all("img")
        count = 0

        for img in img_tags:
            if count >= limit:
                break

            src = img.get("src")
            if not src:
                continue

            img_url = urljoin(url, src)
            if img_url in visited_images or not is_valid_image(img_url):
                continue

            visited_images.add(img_url)
            image = download_image(img_url)
            if image:
                image_id = str(uuid.uuid4())
                extract_faces(image, image_id)
                count += 1

    except Exception as e:
        print(f"[Error] Failed to scrape site: {e}")

# Example usage:
scrape_site("https://bhs.marionschools.net/faculty_and_staff/leadership_team")
