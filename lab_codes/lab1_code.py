from dataclasses import dataclass

@dataclass
class Student:
    student_id: int
    name: str
    branch: str
    percentage: float

s1 = Student(101, "Abhi", "CSE", 85.5)

print("Student Details:")
print(s1)