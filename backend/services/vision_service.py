import os
import requests
from dotenv import load_dotenv

from azure.core.credentials import AzureKeyCredential

from azure.ai.vision.imageanalysis import ImageAnalysisClient
from azure.ai.vision.imageanalysis.models import VisualFeatures

from azure.ai.vision.face import FaceClient
from azure.ai.vision.face.models import (
    FaceDetectionModel,
    FaceRecognitionModel,
)

load_dotenv()

# ---------------- Azure Vision Client ---------------- #

vision_client = ImageAnalysisClient(
    endpoint=os.getenv("VISION_ENDPOINT"),
    credential=AzureKeyCredential(os.getenv("VISION_KEY"))
)

# ---------------- Azure Face Client ---------------- #

face_client = FaceClient(
    endpoint=os.getenv("FACE_ENDPOINT"),
    credential=AzureKeyCredential(os.getenv("FACE_KEY"))
)

# ---------------- Brand Detection ---------------- #

def detect_brands(image_url):
    endpoint = os.getenv("VISION_ENDPOINT").rstrip("/")
    key = os.getenv("VISION_KEY")

    url = f"{endpoint}/vision/v3.2/analyze?visualFeatures=Brands"

    headers = {
        "Ocp-Apim-Subscription-Key": key,
        "Content-Type": "application/json"
    }

    body = {
        "url": image_url
    }

    try:
        response = requests.post(
            url,
            headers=headers,
            json=body,
            timeout=30
        )

        if response.status_code == 200:
            return response.json().get("brands", [])

        return []

    except Exception:
        return []


# ---------------- Image Analysis ---------------- #

def analyze_image(image_url):

    # Azure Vision
    vision_result = vision_client.analyze_from_url(
        image_url=image_url,
        visual_features=[
            VisualFeatures.TAGS,
            VisualFeatures.OBJECTS,
            VisualFeatures.READ
        ]
    )

    vision = vision_result.as_dict()

    # Azure Face
    faces = face_client.detect_from_url(
        url=image_url,
        detection_model=FaceDetectionModel.DETECTION03,
        recognition_model=FaceRecognitionModel.RECOGNITION04,
        return_face_id=False,
        return_face_landmarks=True
    )

    # Brand Detection
    brands = detect_brands(image_url)

    # ---------------- Tags ---------------- #

    tags = []

    for tag in vision.get("tagsResult", {}).get("values", []):
        tags.append({
            "name": tag.get("name"),
            "confidence": round(tag.get("confidence", 0) * 100, 2)
        })

    # ---------------- Objects ---------------- #

    objects = []

    for obj in vision.get("objectsResult", {}).get("values", []):

        if obj.get("tags"):

            objects.append({
                "name": obj["tags"][0]["name"],
                "confidence": round(obj["tags"][0]["confidence"] * 100, 2)
            })

    # ---------------- OCR ---------------- #

    text = []

    for block in vision.get("readResult", {}).get("blocks", []):

        for line in block.get("lines", []):

            text.append(line.get("text"))

    # ---------------- Face Details ---------------- #

    face_details = []

    for face in faces:

        face_details.append({
            "rectangle": {
                "top": face.face_rectangle.top,
                "left": face.face_rectangle.left,
                "width": face.face_rectangle.width,
                "height": face.face_rectangle.height
            }
        })

    # ---------------- Return ---------------- #

    return {
        "tags": tags,
        "objects": objects,
        "text": text,
        "face_count": len(faces),
        "faces": face_details,
        "brands": brands
    }