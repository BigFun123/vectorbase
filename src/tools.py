import base64

def distance_to_probability(dist, max_dist=0.6, min_dist=0.35):
    if dist <= min_dist: return 1.0
    elif dist >= max_dist: return 0.0
    return 1.0 - ((dist - min_dist) / (max_dist - min_dist))

def encode_image_as_base64(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")