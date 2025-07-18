# app/api/check_body.py
import cv2
import numpy as np
from fastapi import APIRouter, File, UploadFile
from fastapi.responses import JSONResponse
from mmpose.apis import inference_topdown
from model.model import get_model

router = APIRouter()

@router.post("/upload-image/")
async def upload_image(file: UploadFile = File(...)):
    
    # Load the model
    model = get_model()
    
    # Read and decode the image
    image = cv2.imdecode(np.frombuffer(await file.read(), np.uint8), cv2.IMREAD_COLOR)
    
    # Perform inference to get keypoints and scores
    result = inference_topdown(model, image)[0].pred_instances
    keypoints = result.keypoints[0]  # Array of (x, y) positions for each keypoint
    keypoint_scores = result.keypoint_scores[0]  # Array of scores for each keypoint

    # Prepare the response with keypoints and their scores
    keypoints_data = [
        {"x": int(kp[0]), "y": int(kp[1]), "score": float(score)}
        for kp, score in zip(keypoints, keypoint_scores)
    ]

    return JSONResponse({
        "keypoints": keypoints_data,
        "full_body": all(score > 0.5 for score in keypoint_scores),
        "message": "Image processed successfully!",
    })
