from fastapi import FastAPI, HTTPException, Path, Query      # API tools
from fastapi.responses import JSONResponse                   # custom response
from pydantic import BaseModel, Field, computed_field        # data validation
from typing import Annotated, Literal, Optional              # type hints
import json                                                  # read and write JSON

# create the FastAPI app
app = FastAPI()


# Patient model: defines and validates the data of a new patient
class Patient(BaseModel):
    # "..." means the field is required
    id: Annotated[str, Field(..., description="ID of the patient", examples=["P001"])]
    name: Annotated[str, Field(..., description="Name of the patient")]
    city: Annotated[str, Field(..., description="City of the patient")]
    age: Annotated[int, Field(..., gt=0, lt=120, description="Age of the patient")]   # gt = greater than, lt = less than
    gender: Annotated[Literal["Male", "Female", "Other"], Field(..., description="Gender of the patient")]  # only these 3 values
    height: Annotated[float, Field(..., gt=0, description="Height in meters")]
    weight: Annotated[float, Field(..., gt=0, description="Weight in kg")]

    # computed field: calculated automatically, the user does not send it
    @computed_field
    @property
    def bmi(self) -> float:
        return round(self.weight / (self.height ** 2), 2)

    # health category based on bmi
    @computed_field
    @property
    def verdict(self) -> str:
        if self.bmi < 18.5:
            return "Underweight"
        elif self.bmi < 25:
            return "Normal"
        elif self.bmi < 30:
            return "Overweight"
        return "Obese"


# model for updating: every field is optional
class Patientupdate(BaseModel):
    # FIX: age must be int, height and weight must be float (they were all str)
    # FIX: same limits as Patient, so wrong values are rejected with a 422 error
    name: Annotated[Optional[str], Field(default=None)]
    city: Annotated[Optional[str], Field(default=None)]
    age: Annotated[Optional[int], Field(default=None, gt=0, lt=120)]
    gender: Annotated[Optional[Literal["Male", "Female", "Other"]], Field(default=None)]
    height: Annotated[Optional[float], Field(default=None, gt=0)]
    weight: Annotated[Optional[float], Field(default=None, gt=0)]


# helper function: read all patients from the file
def load_data():
    with open("patients.json", "r") as f:
        return json.load(f)


# helper function: write all patients back to the file
def save_data(data):
    with open("patients.json", "w") as f:
        json.dump(data, f, indent=4)     # indent makes the file readable


# home route
@app.get("/")
def home():
    return {"API": "Fully functional connected API"}


# about route
@app.get("/about")
def about():
    return {"Hospital": "API for patient and doctor management ..."}


# view all patients
@app.get("/view")
def view():
    return load_data()


# view one patient: patient_id is a path parameter
@app.get("/patient/{patient_id}")
def view_patient(patient_id: str = Path(..., description="ID of the patient", examples=["P001"])):
    data = load_data()

    if patient_id in data:
        return data[patient_id]

    # 404 = not found
    raise HTTPException(status_code=404, detail="Patient not found")


# sort patients: sort_by and order are query parameters
@app.get("/sort")
def sort_patients(
    sort_by: str = Query(..., description="Sort by height, weight or bmi"),
    order: str = Query("asc", description="Sort order: asc or desc"),   # default is asc
):
    valid_fields = ["height", "weight", "bmi"]

    # 400 = bad request
    if sort_by not in valid_fields:
        raise HTTPException(status_code=400, detail=f"Invalid field, choose from {valid_fields}")

    if order not in ["asc", "desc"]:
        raise HTTPException(status_code=400, detail="Invalid order, choose asc or desc")

    data = load_data()

    # key = value to compare, reverse=True means descending
    return sorted(data.values(), key=lambda x: x.get(sort_by, 0), reverse=(order == "desc"))


# add a new patient to the system
@app.post("/create")
def create_patient(patient: Patient):      # request body is validated by the model
    data = load_data()

    # check if the patient already exists
    if patient.id in data:
        raise HTTPException(status_code=400, detail="Patient already exists")

    # add the new patient (id is the key, so exclude it from the record)
    data[patient.id] = patient.model_dump(exclude={"id"})

    save_data(data)

    # 201 = created
    return JSONResponse(status_code=201, content={"message": "Patient created successfully"})


# update an existing patient
@app.put("/edit/{patient_id}")
def update_patient(patient_id: str, patient_update: Patientupdate):
    data = load_data()

    if patient_id not in data:
        raise HTTPException(status_code=404, detail=f"Patient not found with {patient_id}")

    existing_patient_info = data[patient_id]

    # only the fields the user sent
    # FIX: exclude_none=True ignores fields sent as null
    updated_patient_info = patient_update.model_dump(exclude_unset=True, exclude_none=True)

    # the loop only copies the new values
    for key, value in updated_patient_info.items():
        existing_patient_info[key] = value

    # FIX: everything below was inside the loop, now it is outside
    # 1. make a Patient object again, so bmi and verdict are recalculated
    existing_patient_info["id"] = patient_id
    patient_object = Patient(**existing_patient_info)

    # 2. convert back to a dictionary
    # FIX: exclude needs a set {"id"}, not the string 'id'
    data[patient_id] = patient_object.model_dump(exclude={"id"})

    save_data(data)

    # FIX: corrected the spelling of the message
    return JSONResponse(status_code=200, content={"message": "Patient updated successfully"})


# delete a patient
@app.delete("/delete/{patient_id}")
def delete(patient_id: str):
    data = load_data()

    if patient_id not in data:
        raise HTTPException(status_code=404, detail=f"Patient does not exist with ID {patient_id}")

    del data[patient_id]

    save_data(data)

    # FIX: "return" was missing
    return JSONResponse(status_code=200, content={"message": "Patient deleted"})