from typing import Literal, Optional
from pydantic import BaseModel, ValidationError

class Patient(BaseModel):
    name: str
    age: int
    language: Literal["en", "pt"]
    phone: Optional[str] = None

print(Patient(name="Ana", age="34", language="pt"))      # "34" becomes the number 34
try:
    Patient(name="Bob", age="old", language="fr")
except ValidationError as e:
    print(e)                                                 # two clear errors
print(Patient.model_json_schema())                          # the schema you'll send to the model