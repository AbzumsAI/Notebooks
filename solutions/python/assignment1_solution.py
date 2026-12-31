from __future__ import annotations

from math import isfinite


def make_patient() -> dict[str, object]:
    return {
        "full_name": "Jane Doe",
        "age": 45,
        "weight_kg": 70.5,
        "height_m": 1.65,
        "has_diabetes": True,
        "patient_id": "ID202305",
        "report": "The patient tested positive for COVID-19 and negative for diabetes.",
        "systolic_bp": 135,
        "diastolic_bp": 85,
    }


def describe_patient(patient: dict[str, object]) -> list[str]:
    return [f"Your {key} is {value}" for key, value in patient.items()]


def calculate_bmi(weight_kg: float, height_m: float) -> float:
    if not all(isfinite(value) and value > 0 for value in (weight_kg, height_m)):
        raise ValueError("Weight and height must be positive finite numbers.")
    return weight_kg / (height_m ** 2)


def bmi_from_input(read=input) -> float:
    weight_kg = float(read("Weight in kilograms: "))
    height_cm = float(read("Height in centimeters: "))
    return calculate_bmi(weight_kg, height_cm / 100)


def string_exercises(full_name: str, patient_id: str, report: str) -> dict[str, str | bool]:
    first_name, last_name = full_name.split(maxsplit=1)
    return {
        "First name": first_name,
        "Last name": last_name,
        "Unique identifier": f"{last_name}{patient_id}",
        "Uppercase": full_name.upper(),
        "Lowercase": full_name.lower(),
        "Mentions COVID-19": "COVID-19" in report,
        "Summary": f"Patient {full_name} (ID: {patient_id}): {report}",
        "Updated report": report.replace("COVID-19", "influenza"),
    }


def operator_exercises(age: int, bmi: float, systolic: int, diastolic: int, has_diabetes: bool) -> dict[str, bool]:
    adult = age >= 18
    normal_bmi = 18.5 <= bmi < 25
    hypertensive = systolic >= 140 or diastolic >= 90
    return {
        "Adult": adult,
        "BMI in range": normal_bmi,
        "Hypertension flag": hypertensive,
        "Adult and diabetic": adult and has_diabetes,
        "No hypertension flag and BMI in range": not hypertensive and normal_bmi,
        "Diabetes or hypertension flag": has_diabetes or hypertensive,
        "Age between 30 and 50": 30 <= age <= 50,
        "Systolic pressure divisible by 5": systolic % 5 == 0,
    }


def demo(read=input, write=print) -> None:
    patient = make_patient()
    for line in describe_patient(patient):
        write(line)

    weight_kg, height_cm = 70, 175
    bmi = calculate_bmi(weight_kg, height_cm / 100)
    write(f"BMI: {bmi:.2f} ({type(bmi).__name__})")
    write(f"BMI from input: {bmi_from_input(read):.2f}")

    strings = string_exercises(str(patient["full_name"]), str(patient["patient_id"]), str(patient["report"]))
    flags = operator_exercises(
        int(patient["age"]), calculate_bmi(float(patient["weight_kg"]), float(patient["height_m"])),
        int(patient["systolic_bp"]), int(patient["diastolic_bp"]), bool(patient["has_diabetes"]),
    )
    for label, value in [*strings.items(), *flags.items()]:
        write(f"{label}: {value}")


if __name__ == "__main__":
    try:
        demo()
    except (ValueError, EOFError):
        print("Enter a positive weight and height.")
