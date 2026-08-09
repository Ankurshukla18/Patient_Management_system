from fastapi import FastAPI, Path, HTTPException, Query
from pydantic import BaseModel, Field, computed_field
from fastapi.responses import JSONResponse
from typing import Annotated, Optional, Literal
import json

app = FastAPI()

class Patient(BaseModel):
    Patient_id : Annotated[str, Field(..., description="enter the patient id", example="P001")]
    Patient_name : Annotated[str,Field(..., max_length=20, description="Enter the name of the patient", example="Ankur shukla")]
    city : Annotated[str, Field(..., description="Enter the city", example="Kanpur")]
    Age : Annotated[int, Field(..., gt=0, lt=100, description="Age should be greater than 0 and less than 100")]
    Gender : Annotated[Literal["Male", "Female", "Other"], Field(..., description="Enter the gender of the patient")]
    Height : Annotated[float, Field(..., gt=0, description= "Enter the Height of the Patient in feet/inches")]
    Weight : Annotated[float, Field(..., gt = 0, description="Enter the Weight of the Patient in Kg")]


    @computed_field
    @property
    def calculate_bmi(self) -> float:
        bmi = round((self.Weight)/(self.Height ** 2),2)
        return bmi


class PatientUpdate(BaseModel):
    Patient_name : Annotated[Optional[str], Field(default=None)]
    city : Annotated[Optional[str], Field(default=None)]
    Age : Annotated[Optional[int], Field(default=None, gt=0)]
    Gender : Annotated[Optional[Literal["Male", "Female", "Other"]], Field(default=None)]
    Height : Annotated[Optional[float], Field(default=None, gt=0)]
    Weight : Annotated[Optional[float], Field(default=None,gt=0)]
   


def load_data():
    with open("patient.json", "r") as f:
        data = json.load(f)
    return data

def save_data(data):
    with open("patient.json", "w") as f:
        json.dump(data,f)

@app.get("/")
def hello():
    return {"message" : "Backend is running"}

@app.get("/view")
def view():
    data = load_data()
    return data


# PATH PARAMETERS -- it is used to pass parameters in the URL path. It is used to identify a specific resource.
# it is used in GET, PUT, DELETE requests to identify a specific resource. In FastAPI, we can define path parameters using the path function parameter.
# we can add validation to the path parameters using the Path function. we can also add description and example to the path parameters using the Path function.


#HTTPException is used to raise an exception when the requested resource is not found. It is used to return a http status code and a detail message when the requested resource is not found.

@app.get("/patient/{patient_id}")
def view_patient(patient_id : str = Path(..., description= "Enter the patient id", examples=["P001"])):
    data = load_data()
    if patient_id in data:
        return data[patient_id]
    raise HTTPException(status_code=404, detail = "Patient not found")

# QUERY PARAMETERS -- it is used to pass parameters in the URL query string. It is used to filter or sort the data.

@app.get("/sort")
def sort_patients(sort_by : str = Query(..., description="Enter the field to sort by ", examples = ["Age, Weight, Height"]),
                  order : str = Query("asc", description="Enter the order to sort by ", examples = ["asc, desc"])):
    valid_field = ["Age", "Weight", "Height"]
    if sort_by not in valid_field:
        raise HTTPException(status_code = 400, detail = f"Invalid field to sort by, Valid fields are {valid_field}")
    if order not in ['asc', 'desc']:
        raise HTTPException(status_code = 400, detail = "Invalid order to sort. The valid order is [asc or desc]")

    data = load_data()

    sorted_data = sorted(data.values(), key = lambda x: x[sort_by], reverse = (order == "desc"))

    return list(sorted_data)


#REQUEST BODY - it is the data that we send to the server in the body of the request.
#It is used to send data to the server for creating or updating a resource.
#it is used in POST and PUT requests to send data to the server. It is used to create or update a resource on the server.
#In FastAPI, we can define a request body using Pydantic models.

@app.post("/creat")
def create_patient(new_patient : Patient):

    #load existind data
    data = load_data()

    #check if the patient is already exist or not
    if new_patient.Patient_id in data:
        raise HTTPException(status_code=400, detail="Patient already exist")
    
    #add new patient in the database
    data[new_patient.Patient_id]  = new_patient.model_dump(exclude=["patient_id"])

    #save on json file
    save_data(data)

    return JSONResponse(status_code=201, content={"Message" : "Patient created Successfully"})


@app.put("/edit/{Patient_id}")
def update_patient(Patient_id : str, patient_update : PatientUpdate):
    data = load_data()
    if Patient_id not in data:
        raise HTTPException(status_code=404, detail="patient does not exist")
    existing_patient_info = data[Patient_id]

    updated_patient_info = patient_update.model_dump(exclude_unset=True)

    for key, value in updated_patient_info.items():
        existing_patient_info[key] = value

    existing_patient_info["Patient_id"] = Patient_id
    patient_pydantic_obejct = Patient(**existing_patient_info)

    existing_patient_info = patient_pydantic_obejct.model_dump(exclude= "Patient_id")

    data[Patient_id] = existing_patient_info

    save_data(data)

    return JSONResponse(status_code=200, content={"Message" : "Patient updated successfully"})



@app.delete("/delete{patient_id}")
def delete_patiet(patient_id : str):
    data = load_data()

    if patient_id not in data:
        raise HTTPException(status_code=404, detail="patient not found")

    del data[patient_id]

    save_data(data)

    return JSONResponse(status_code=200, content={"message" : "Patient is deleted successfully"})