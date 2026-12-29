from fastapi import FastAPI
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, computed_field
from typing import Literal, Annotated
import pickle
import pandas as pd
import sklearn
from sklearn import pipeline
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()   

@app.get("/")
def home():
    return FileResponse("index.html")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5500", "http://127.0.0.1:8000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

with open("model.pkl", "rb") as f:
    model = pickle.load(f)



# Replace with the same city lists you used to train the model
tier_1_city = ["Mumbai", "Delhi", "Bangalore"]
tier_2_city = ["Jaipur", "Indore", "Lucknow"]


class UserInput(BaseModel):
    age: Annotated[int, Field(..., gt=0, le=120, description="Age of the person")]
    weight: Annotated[float, Field(..., gt=0, description="Weight in kg")]
    height: Annotated[float, Field(..., gt=0, lt=2.5, description="Height in metres")]
    income_lpa: Annotated[float, Field(..., gt=0, description="Income in LPA")]
    smoker: Annotated[bool, Field(..., description="Whether the person smokes")]
    city: Annotated[str, Field(..., description="City of the person")]
    occupation: Annotated[
        Literal["retired", "unemployed", "business_owner", "government_job",
                "private_job", "freelancer", "student"],
        Field(..., description="Occupation of the person")
    ]

    @computed_field
    @property
    def bmi(self) -> float:
        return self.weight / (self.height ** 2)

    @computed_field
    @property
    def life_style_risk(self) -> str:
        if self.smoker and self.bmi > 30:
            return "high"
        elif self.smoker and self.bmi > 27:
            return "medium"
        return "low"

    @computed_field
    @property
    def age_group(self) -> str:
        if self.age < 25:
            return "young"
        elif self.age < 45:
            return "adult"
        elif self.age < 60:
            return "middle_aged"
        return "senior"

    @computed_field
    @property
    def city_tier(self) -> int:
        if self.city in tier_1_city:
            return 1
        elif self.city in tier_2_city:
            return 2
        return 3


@app.post("/predict")
def predict(data: UserInput):
    input_df = pd.DataFrame([{
        "bmi": data.bmi,
        "age_group": data.age,
        "life_style_risk": data.life_style_risk,
        "city_tier": data.city_tier,
        "income_lpa": data.income_lpa,
        "occupation": data.occupation
    }])


    prediction = model.predict(input_df)[0]

    return JSONResponse(status_code=200, content={"prediction": prediction})