# FastAPI endpoint skeleton
from fastapi import FastAPI, File, UploadFile
from fastapi.responses import JSONResponse
import google.generativeai as genai
import base64

app = FastAPI()
genai.configure(api_key="AIzaSyCcQUH_Yja51arkLfMpi25xphhdMkRspsA")

@app.post("/translate")
async def translate(
    file: UploadFile,
    lang1: str,
    lang2: str,
    emphasis: int  # 1-4 scale: 1=only lang1, 2=more lang1, 3=more lang2, 4=only lang2
):
    # Read uploaded file
    content = await file.read()
    base64_image = base64.b64encode(content).decode()
    
    # Call Gemini Vision
    model = genai.GenerativeModel("gemini-2.0-flash")
    
    # Validate emphasis
    if not isinstance(emphasis, int) or emphasis < 1 or emphasis > 4:
        return JSONResponse(status_code=400, content={"error": "`emphasis` must be an integer between 1 and 4."})

    # Map emphasis to percentages where:
    # 1 -> 100% lang1 / 0% lang2
    # 2 -> 75% lang1 / 25% lang2
    # 3 -> 25% lang1 / 75% lang2
    # 4 -> 0% lang1 / 100% lang2
    emphasis_map = {1: 100, 2: 75, 3: 25, 4: 0}
    lang1_pct = emphasis_map[emphasis]
    lang2_pct = 100 - lang1_pct

    prompt = f"""Extract the problem/question from this image and solve it. Then provide the solution in the requested languages with the following emphasis:
    - {lang1} (emphasis: {lang1_pct}%)
    - {lang2} (emphasis: {lang2_pct}%)

    Emphasis meaning: 1=only {lang1}, 2=mostly {lang1}, 3=mostly {lang2}, 4=only {lang2}.

    First extract and understand the problem, then solve it step by step.
    
    Format the response exactly as:
    [{lang1}]
    [solution here in {lang1}]

    [{lang2}]
    [solution here in {lang2}]
    """
    
    response = model.generate_content([
        {"mime_type": "image/jpeg", "data": base64_image},
        prompt
    ])
    
    return {"result": response.text}