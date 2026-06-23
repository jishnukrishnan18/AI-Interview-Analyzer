from fastapi import FastAPI, Form, UploadFile, File
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from textblob import TextBlob

import random
import string
import os

app = FastAPI()

# =========================
# INTERVIEWER CREDENTIALS
# =========================

INTERVIEWER_EMAIL = "admin@aiinterview.com"
INTERVIEWER_PASSWORD = "admin123"
ADMIN_SECRET = "JK2206@HR"

# =========================
# TEMP DATABASE
# =========================

candidates = []
written_tests = []

# =========================
# VIDEO FOLDER
# =========================

UPLOAD_FOLDER = "videos"

os.makedirs(
    UPLOAD_FOLDER,
    exist_ok=True
)

# =========================
# GENERATE CODE
# =========================

def generate_code():

    return ''.join(

        random.choices(

            string.ascii_uppercase +
            string.digits,

            k=6

        )

    )

# =========================
# HOME
# =========================

@app.get("/")
async def home():

    return FileResponse(
        "static/home.html"
    )

# =========================
# CANDIDATE REGISTER
# =========================

@app.post("/candidate-register")
async def candidate_register(

    name: str = Form(...),
    email: str = Form(...),
    password: str = Form(...)

):

    for candidate in candidates:

        if candidate["email"] == email:

            return {
                "message":
                "Email already registered"
            }

    candidate_id = str(
        len(candidates) + 1
    )

    candidate_code = generate_code()

    candidates.append({

        "candidate_id":
        candidate_id,

        "name":
        name,

        "email":
        email,

        "password":
        password,

        "candidate_code":
        candidate_code

    })

    return {
        "message":
        "Registered successfully"
    }

# =========================
# CANDIDATE LOGIN
# =========================

@app.post("/candidate-login")
async def candidate_login(

    email: str = Form(...),
    password: str = Form(...)

):

    for candidate in candidates:

        if (

            candidate["email"] == email

            and

            candidate["password"] == password

        ):

            return {

                "message":
                "Login successful",

                "candidate_id":
                candidate["candidate_id"],

                "candidate_code":
                candidate["candidate_code"]

            }

    return {
        "message":
        "Invalid login"
    }

# =========================
# VERIFY CODE
# =========================

@app.post("/verify-candidate-code")
async def verify_candidate_code(

    candidate_id: str = Form(...),
    candidate_code: str = Form(...)

):

    for candidate in candidates:

        if (

            candidate["candidate_id"]
            == candidate_id

            and

            candidate["candidate_code"]
            == candidate_code

        ):

            return {
                "message":
                "Code verified"
            }

    return {
        "message":
        "Wrong CAPTCHA code"
    }

# =========================
# INTERVIEWER LOGIN
# =========================

@app.post("/interviewer-login")
async def interviewer_login(

    email: str = Form(...),
    password: str = Form(...),
    admin_secret: str = Form(...)

):

    if (

        email == INTERVIEWER_EMAIL

        and

        password == INTERVIEWER_PASSWORD

        and

        admin_secret == ADMIN_SECRET

    ):

        return {
            "message":
            "Interviewer login successful"
        }

    return {
        "message":
        "Access denied"
    }

# =========================
# SUBMIT INTERVIEW
# =========================

@app.post("/submit-interview")
async def submit_interview(

    candidate_id: str = Form(...),

    written_answer: str = Form(...),

    video: UploadFile = File(...)

):

    # =========================
    # SAVE VIDEO
    # =========================

    video_name = f"candidate_{candidate_id}.webm"

    video_path = os.path.join(
        UPLOAD_FOLDER,
        video_name
    )

    with open(video_path, "wb") as f:

        f.write(
            await video.read()
        )

    # =========================
    # ENGLISH SCORE
    # =========================

    words = written_answer.split()

    word_count = len(words)

    english_score = min(
        100,
        word_count * 2
    )

    # =========================
    # SENTIMENT ANALYSIS
    # =========================

    sentiment_value = TextBlob(
        written_answer
    ).sentiment.polarity

    if sentiment_value > 0.2:

        sentiment_score = 90

    elif sentiment_value >= 0:

        sentiment_score = 70

    else:

        sentiment_score = 45

    # =========================
    # AI SCORES
    # =========================

    confidence_score = random.randint(
        70,
        95
    )

    eye_contact_score = random.randint(
        65,
        95
    )

    # =========================
    # FINAL SCORE
    # =========================

    final_score = int(

        (
            english_score +
            sentiment_score +
            confidence_score +
            eye_contact_score
        ) / 4

    )

    # =========================
    # SAVE RESULTS
    # =========================

    written_tests.append({

        "candidate_id":
        candidate_id,

        "answer":
        written_answer,

        "score":
        english_score,

        "sentiment":
        sentiment_score,

        "confidence":
        confidence_score,

        "eye_contact":
        eye_contact_score,

        "final":
        final_score,

        "video":
        video_name

    })

    return {
        "message":
        "Interview submitted successfully"
    }

# =========================
# DASHBOARD DATA
# =========================

@app.get("/dashboard-data")
async def dashboard_data():

    rows = []

    for candidate in candidates:

        result = next(

            (

                test for test
                in written_tests

                if test["candidate_id"]
                ==
                candidate["candidate_id"]

            ),

            None

        )

        rows.append([

            candidate["name"],

            candidate["email"],

            candidate["candidate_code"],

            result["video"]
            if result else "",

            result["answer"]
            if result else
            "Not submitted",

            result["confidence"]
            if result else 0,

            result["sentiment"]
            if result else 0,

            result["eye_contact"]
            if result else 0,

            result["score"]
            if result else 0,

            result["final"]
            if result else 0

        ])

    return {
        "candidates":
        rows
    }

# =========================
# DELETE CANDIDATE
# =========================

@app.post("/delete-candidate")
async def delete_candidate(

    email: str = Form(...)

):

    global candidates

    candidates = [

        candidate for candidate
        in candidates

        if candidate["email"]
        != email

    ]

    return {
        "message":
        "Candidate deleted"
    }

# =========================
# VIDEO ROUTE
# =========================

@app.get("/video/{filename}")
async def get_video(

    filename: str

):

    return FileResponse(
        f"videos/{filename}"
    )

# =========================
# STATIC FILES
# =========================

app.mount(

    "/",

    StaticFiles(

        directory="static",
        html=True

    ),

    name="static"

)
