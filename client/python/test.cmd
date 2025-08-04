echo {"task":"ping"} | python test.py
echo {"task":"status"} | python test.py
echo {"task":"text", "prompt": "say something about anteaters", "temperature": 0.1} | python test.py
echo {"task":"image_path", "image_path": "../data/testdata/face.jpg"} | python test.py

