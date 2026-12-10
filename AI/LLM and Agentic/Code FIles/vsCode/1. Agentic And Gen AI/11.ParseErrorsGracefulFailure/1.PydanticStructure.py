
from pydantic import (
    BaseModel,
    Field,
    ValidationError,
    field_validator,
    model_validator
)


# =====================================
# STEP 1: CREATE STUDENT MODEL
# =====================================

class Student(BaseModel):

    name: str = Field(min_length=2)

    age: int = Field(gt=0, lt=100)

    email: str

    marks: float = Field(ge=0, le=100)

    course: str = Field(min_length=2)


    # =====================================
    # STEP 2: VALIDATE EMAIL
    # =====================================

    @field_validator("email")
    @classmethod
    def check_email(cls, value):

        if "@" not in value:
            raise ValueError("Email must contain @")

        if "." not in value.split("@")[-1]:
            raise ValueError("Invalid email domain")

        return value.lower()


    # =====================================
    # STEP 3: VALIDATE NAME
    # =====================================

    @field_validator("name")
    @classmethod
    def check_name(cls, value):

        value = value.strip()

        if not value.replace(" ", "").isalpha():
            raise ValueError("Name must contain letters only")

        return value.title()


    # =====================================
    # STEP 4: VALIDATE MULTIPLE FIELDS
    # =====================================

    @model_validator(mode="after")
    def check_student(self):

        if self.age < 18 and self.marks < 50:
            raise ValueError(
                "Students under 18 must have at least 50 marks"
            )

        return self


# =====================================
# STEP 5: CREATE VALID STUDENT
# =====================================

print("\n========== VALID STUDENT ==========")

try:

    student = Student(
        name="john smith",
        age=22,
        email="JOHN@GMAIL.COM",
        marks=85,
        course="Python Programming"
    )

    print("Student registered successfully!")
    print("Name:", student.name)
    print("Age:", student.age)
    print("Email:", student.email)
    print("Marks:", student.marks)
    print("Course:", student.course)

except ValidationError as e:

    print("Registration failed!")
    print(e)


# =====================================
# STEP 6: CREATE INVALID STUDENT
# =====================================

print("\n========== INVALID STUDENT ==========")

try:

    student = Student(
        name="J",
        age=-5,
        email="wrongemail",
        marks=150,
        course="Python"
    )

except ValidationError as e:

    print("Registration rejected!")

    for error in e.errors():

        print("\nField:", error["loc"])
        print("Problem:", error["msg"])


# =====================================
# STEP 7: TEST MODEL VALIDATOR
# =====================================

print("\n========== MODEL VALIDATION ==========")

try:

    student = Student(
        name="Emma",
        age=16,
        email="emma@gmail.com",
        marks=30,
        course="Python"
    )

except ValidationError as e:

    print("Student rejected!")

    for error in e.errors():
        print(error["msg"])


print("\n========== PROGRAM FINISHED ==========")
