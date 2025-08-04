import os
import uuid
import json
import requests
from PIL import Image
from io import BytesIO
from bs4 import BeautifulSoup
import face_recognition
from urllib.parse import urljoin
from playwright.sync_api import sync_playwright
import cv2
import numpy as np
import hashlib
import sys

url = "https://www.herzlia.com/campus/herzlia-high-school/"

if len(sys.argv) > 1:
    url = sys.argv[1]

# Output directories
os.makedirs("faces", exist_ok=True)
os.makedirs("vectors", exist_ok=True)
os.makedirs("raw_images", exist_ok=True)

def encoding_to_hash(encoding, precision=4):
    rounded = [round(x, precision) for x in encoding]
    encoded_str = json.dumps(rounded, separators=(',', ':'))
    return hashlib.sha256(encoded_str.encode('utf-8')).hexdigest()

def is_valid_image(url):
    return url.lower().endswith(('.jpg', '.jpeg', '.png'))

def download_image(url, image_id):
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/114.0 Safari/537.36",
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()

        content = response.content
        img = Image.open(BytesIO(content))

        ext = img.format.lower()
        raw_path = f"raw_images/{image_id}.{ext}"
        img.save(raw_path)
        print(f"[Saved] Raw image: {raw_path}")

        return img, content  # return both PIL image and byte content

    except Exception as e:
        print(f"[Error] Could not download {url}: {e}")
        return None, None

def extract_faces(image, image_id, image_bytes, img_url, name = None):
    try:
        image_array = face_recognition.load_image_file(BytesIO(image_bytes))
        face_locations = face_recognition.face_locations(image_array)
        face_encodings = face_recognition.face_encodings(image_array, face_locations)

        for i, (location, encoding) in enumerate(zip(face_locations, face_encodings)):
            top, right, bottom, left = location
            face_image = image.crop((left, top, right, bottom))

            # Convert PIL image to OpenCV format
            face_cv = cv2.cvtColor(np.array(face_image), cv2.COLOR_RGB2BGR)

            # Show face in OpenCV window
            window_name = f"Face {i} from {image_id}"
            cv2.imshow(window_name, face_cv)
            print(f"[Preview] Showing {window_name}")
            cv2.waitKey(500)  # wait 500ms, or use 0 to wait for keypress
            cv2.destroyWindow(window_name)
            
            hash_id = encoding_to_hash(encoding)


            # Save image and vector
            face_filename = f"faces/{hash_id}.jpg"
            json_filename = f"vectors/{hash_id}.json"

            face_image.save(face_filename)

            json_data = {
                "image_url": img_url,
                "encoding": encoding.tolist()
            }
            
            if name:
                json_data["name"] = name

            with open(json_filename, 'w') as f:
                json.dump(json_data, f, indent=2)

            print(f"[Saved] Face {i} from {image_id}")

    except Exception as e:
        print(f"[Error] Failed to extract faces from image {image_id}: {e}")
        
        
def get_nearby_text(img_tag):
    # Priority: alt, title, aria-label
    for attr in ['alt', 'title', 'aria-label']:
        text = img_tag.get(attr)
        if text:
            return text.strip()

    # Check parent elements like <figure>, <div>
    parent = img_tag.find_parent()
    if parent:
        figcaption = parent.find('figcaption')
        if figcaption and figcaption.get_text(strip=True):
            return figcaption.get_text(strip=True)

        # Sibling tags (e.g., <p>, <span>)
        for sib in parent.find_all(['p', 'span', 'div'], recursive=False):
            text = sib.get_text(strip=True)
            if text and len(text.split()) <= 10:  # limit to likely name phrases
                return text

    return None        

def scrape_site_with_playwright(url, limit=20):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        page = context.new_page()

        print(f"[Visit] {url}")
        page.goto(url, timeout=60000)
        html = page.content()
        browser.close()

    soup = BeautifulSoup(html, 'html.parser')
    img_tags = soup.find_all("img")
    
    visited = set()
    count = 0

    for img in img_tags:
        if count >= limit:
            break

        src = img.get("src")
        if not src:
            continue

        img_url = urljoin(url, src)
        if img_url in visited or not is_valid_image(img_url):
            continue

        visited.add(img_url)
        image_id = str(uuid.uuid4())
        image, image_bytes = download_image(img_url, image_id)
        name = get_nearby_text(img)
        
        if image and image_bytes:
            extract_faces(image, image_id, image_bytes, img_url, name)
            count += 1

# Example usage:
#//scrape_site_with_playwright("https://bhs.marionschools.net/faculty_and_staff/leadership_team")
scrape_site_with_playwright(url)

