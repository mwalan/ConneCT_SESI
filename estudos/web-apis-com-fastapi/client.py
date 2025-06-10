
import requests

# Path to your local image file
image_path = "../../data/docs-web/cnh2.jpg"

# FastAPI server URL
url = "http://localhost:8000/predict"

# Read the image file in binary mode
with open(image_path, "rb") as img_file:
    files = {"file": (image_path, img_file, "image/jpeg")}
    response = requests.post(url, files=files)

# Check if the request was successful
if response.status_code == 200:
    result = response.json()
    print("Received response from server:")
    print(result)
else:
    print(f"Request failed with status code {response.status_code}")
    print(response.text)
