from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from services.blob_service import upload_image
from services.vision_service import analyze_image

app = FastAPI(
    title="VisionX AI",
    version="2.0.0",
    description="Azure AI Vision + Azure AI Face Detection + Brand Detection"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {
        "status": "success",
        "message": "🚀 VisionX AI Backend Running Successfully!"
    }


@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    try:
        # Upload image to Azure Blob Storage
        image_url = upload_image(file)

        print(f"Uploaded Image: {image_url}")

        # Analyze image
        analysis = analyze_image(image_url)

        # Return response
        return {
            "status": "success",
            "filename": file.filename,
            "image_url": image_url,
            "tags": analysis["tags"],
            "objects": analysis["objects"],
            "text": analysis["text"],
            "face_count": analysis["face_count"],
            "faces": analysis["faces"],
            "brands": analysis["brands"]
        }

    except Exception as e:
        print("ERROR:", e)
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )