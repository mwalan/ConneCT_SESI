
from fastapi import FastAPI, UploadFile, File
from fastapi.responses import JSONResponse
import uvicorn

# ====== PLACE TO LOAD YOUR MODEL ======
# For example:
# from your_model_lib import load_model
# model = load_model('path_to_your_model.pt')
# ======================================

app = FastAPI()

@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    # Read image content (sleeps while reading to prevent blocking the server)
    image_bytes = await file.read()

    # ====== PLACE TO RUN YOUR MODEL ======
    # For example, decode the image and run:
    # result = model.predict(image_bytes)
    # ======================================

    # For now, simulate a dummy result
    result = {
        "valid": True,
        "readable": True,
        "data":
        {
            "name": "Jose da Silva",
            "RG": "2874612",
            "CPF": "81726371",
            "address": "Av Jose da Silva, 999"
        }
    }

    return JSONResponse(content=result)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
