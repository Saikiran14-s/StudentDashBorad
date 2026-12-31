from dataclasses import dataclass, asdict
from datetime import datetime
import csv
import json
import os

import pandas as pd
import matplotlib.pyplot as plt


# File names
JSON_FILE = "students.json"
CSV_FILE = "students.csv"


# Lambda function
calculate_average = lambda total, count: total / count if count else 0


# Dataclass
@dataclass
class Student:
    student_id: str
    name: str
    subjects: dict
    study_date: str | None
    total_hours: float | None
    average_hours: float | None
    status: str


# Accept valid study hours
def get_hours(subject):
    while True:
        value = input(
            f"Enter study hours for {subject} (Press Enter to skip): "
        ).strip()

        if value == "":
            return None

        try:
            hours = float(value)
        except ValueError:
            print("Invalid input! Enter a number.")
            continue

        # This also rejects "nan" and "inf"
        if 0 <= hours <= 24:
            return hours
        print("Hours must be between 0 and 24.")


# Validate date
def get_date():
    while True:
        study_date = input(
            "Enter Date (DD-MM-YYYY) (Press Enter to skip): "
        ).strip()

        if study_date == "":
            return None

        try:
            datetime.strptime(study_date, "%d-%m-%Y")
            return study_date
        except ValueError:
            print("Invalid date format! Use DD-MM-YYYY.")


# Calculate study status
def get_status(total):
    if total >= 9:
        return "Good Study Schedule"
    elif total >= 5:
        return "Moderate Study Schedule"
    return "Increase Study Hours"


# Recalculate total, average and status
def calculate_results(student):
    if all(value is not None for value in student.subjects.values()):
        student.total_hours = sum(student.subjects.values())
        student.average_hours = calculate_average(
            student.total_hours, len(student.subjects)
        )
        student.status = get_status(student.total_hours)
    else:
        student.total_hours = None
        student.average_hours = None
        student.status = "Incomplete Study Hours"


# Save student records in JSON
def save_json(students):
    try:
        student_data = [asdict(student) for student in students]
        with open(JSON_FILE, "w", encoding="utf-8") as file:
            json.dump(student_data, file, indent=4)
        print("Student records saved in JSON successfully!")
    except OSError as error:
        print("Error saving JSON file:", error)


# Load student records from JSON (returns None if the file cannot be read)
def load_json():
    try:
        with open(JSON_FILE, "r", encoding="utf-8") as file:
            student_data = json.load(file)

        students = [Student(**record) for record in student_data]
        print("Student records loaded successfully!")
        return students

    except FileNotFoundError:
        print("No existing JSON file found. Starting new records.")
        return []
    except (OSError, ValueError, TypeError) as error:
        print("Error reading JSON file:", error)
        return None


# Add student
def add_student(students):
    print("\n--- ADD STUDENT DETAILS ---")

    student_id = input("Enter Student ID: ").strip()
    if not student_id:
        print("Student ID cannot be empty.")
        return

    if any(student.student_id == student_id for student in students):
        print("Student ID already exists!")
        return

    name = input("Enter Student Name (Press Enter to skip): ").strip()
    if not name:
        name = "Not Provided"

    while True:
        try:
            number_of_subjects = int(input("Enter number of subjects: "))
            if number_of_subjects > 0:
                break
            print("Enter at least one subject.")
        except ValueError:
            print("Enter a valid whole number.")

    subjects = {}
    for index in range(number_of_subjects):
        subject = input(f"Enter Subject {index + 1}: ").strip()

        while not subject or subject in subjects:
            print("Subject name cannot be empty or duplicated.")
            subject = input(f"Enter Subject {index + 1}: ").strip()

        subjects[subject] = get_hours(subject)

    student = Student(
        student_id=student_id,
        name=name,
        subjects=subjects,
        study_date=get_date(),
        total_hours=None,
        average_hours=None,
        status=""
    )
    calculate_results(student)

    students.append(student)
    save_json(students)
    print("\nStudent record added successfully!")


# Display one student
def display_student(student):
    print("\nStudent ID:", student.student_id)
    print("Student Name:", student.name)
    print("Study Date:", student.study_date or "Not Provided")
    print("\nSubject-wise Study Hours:")

    for subject, hours in student.subjects.items():
        print(f"{subject}: {hours if hours is not None else 'Not Provided'}")

    if student.total_hours is not None:
        print("Total Hours:", round(student.total_hours, 2))
        print("Average Hours:", round(student.average_hours, 2))
    else:
        print("Total Hours: Not Available")
        print("Average Hours: Not Available")

    print("Study Status:", student.status)
    print("-" * 50)


# View all students
def view_students(students):
    print("\n--- ALL STUDENT RECORDS ---")

    if not students:
        print("No student records available.")
        return

    for student in students:
        display_student(student)


# Search student
def search_student(students):
    student_id = input("\nEnter Student ID to search: ").strip()

    for student in students:
        if student.student_id == student_id:
            print("\nStudent Found!")
            display_student(student)
            return

    print("Student record not found.")


# Update study hours
def update_student(students):
    student_id = input("\nEnter Student ID to update: ").strip()

    for student in students:
        if student.student_id == student_id:
            print("\nStudent Found!")
            print("Press Enter to keep the current value.")

            for subject in student.subjects:
                hours = get_hours(subject)
                if hours is not None:
                    student.subjects[subject] = hours

            new_date = get_date()
            if new_date is not None:
                student.study_date = new_date

            calculate_results(student)
            save_json(students)
            print("\nStudent record updated successfully!")
            return

    print("Student record not found.")


# Delete student
def delete_student(students):
    student_id = input("\nEnter Student ID to delete: ").strip()

    for student in students:
        if student.student_id == student_id:
            students.remove(student)
            save_json(students)
            print("Student record deleted successfully!")
            return

    print("Student record not found.")


# Display class summary
def class_summary(students):
    if not students:
        print("No student records available.")
        return

    valid_students = [
        student for student in students
        if student.total_hours is not None
    ]

    print("\n--- CLASS SUMMARY ---")
    print("Total Students:", len(students))

    if not valid_students:
        print("No complete study-hour records available.")
        return

    total_hours = sum(student.total_hours for student in valid_students)
    average_hours = calculate_average(total_hours, len(valid_students))

    highest_student = max(
        valid_students, key=lambda student: student.total_hours
    )

    print("Students with complete hours:", len(valid_students))
    print("Total Study Hours:", round(total_hours, 2))
    print("Class Average:", round(average_hours, 2))
    print("\nHighest Study Hours Student:")
    print("Name:", highest_student.name)
    print("Hours:", round(highest_student.total_hours, 2))


# Display students with good study schedules
def good_students(students):
    result = [
        student.name for student in students
        if student.status == "Good Study Schedule"
    ]

    print("\n--- GOOD STUDY SCHEDULE STUDENTS ---")
    if result:
        for name in result:
            print(name)
    else:
        print("No students found.")


# Export student records to CSV
def export_csv(students):
    if not students:
        print("No student records available to export.")
        return

    try:
        fieldnames = [
            "Student_ID", "Name", "Subjects", "Study_Date",
            "Total_Hours", "Average_Hours", "Status"
        ]

        with open(CSV_FILE, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()

            for student in students:
                writer.writerow({
                    "Student_ID": student.student_id,
                    "Name": student.name,
                    "Subjects": json.dumps(student.subjects),
                    "Study_Date": student.study_date,
                    "Total_Hours": student.total_hours,
                    "Average_Hours": student.average_hours,
                    "Status": student.status
                })

        print("Student dataset exported to CSV successfully!")
    except OSError as error:
        print("Error exporting CSV file:", error)


# Read and display CSV using Pandas
def view_csv_dataset():
    try:
        # Read IDs as text so that "001" does not become 1
        df = pd.read_csv(CSV_FILE, dtype={"Student_ID": str})
        print("\n--- STUDENT DATASET FROM CSV ---")
        print(df.to_string(index=False))
        print("\nDataset Information:")
        print("Total Records:", len(df))
        print("Total Columns:", len(df.columns))
        print("\nColumn Names:")
        print(df.columns.tolist())
    except FileNotFoundError:
        print("CSV file not found. Export the dataset first.")
    except (pd.errors.EmptyDataError, pd.errors.ParserError) as error:
        print("Error reading CSV file:", error)


# Identify and remove duplicate records
def remove_duplicates():
    try:
        df = pd.read_csv(CSV_FILE, dtype={"Student_ID": str})
        print("\n--- DUPLICATE RECORD ANALYSIS ---")

        duplicates = df[df.duplicated(subset=["Student_ID"], keep=False)]
        print("\nDuplicate Records:")
        if duplicates.empty:
            print("No duplicate Student IDs found.")
        else:
            print(duplicates.to_string(index=False))

        duplicate_count = df.duplicated(
            subset=["Student_ID"], keep="first"
        ).sum()
        print("\nTotal Duplicate Records:", duplicate_count)

        cleaned_df = df.drop_duplicates(
            subset=["Student_ID"], keep="first"
        )

        print("\n--- CLEANED DATASET ---")
        print(cleaned_df.to_string(index=False))
        print("\nRecords after removing duplicates:", len(cleaned_df))

        cleaned_df.to_csv(CSV_FILE, index=False)
        print("Cleaned dataset saved to students.csv.")

    except FileNotFoundError:
        print("CSV file not found. Export dataset first.")
    except (pd.errors.EmptyDataError, pd.errors.ParserError, KeyError) as error:
        print("Error processing CSV file:", error)


# Read and display JSON using Pandas
def view_json_dataset():
    if not os.path.exists(JSON_FILE):
        print("JSON file not found.")
        return

    try:
        df = pd.read_json(JSON_FILE, dtype={"student_id": str})
        print("\n--- STUDENT DATASET FROM JSON ---")
        print(df.to_string(index=False))
        print("\nDataset Information:")
        print("Total Records:", len(df))
        print("Total Columns:", len(df.columns))
        print("\nColumn Names:")
        print(df.columns.tolist())
    except (OSError, ValueError, TypeError) as error:
        print("Error reading JSON file:", error)


# Student Management submenu
def student_management_menu(students):
    while True:
        print("\n--- STUDENT MANAGEMENT ---")
        print("1. Add Student Details")
        print("2. View All Students")
        print("3. Search Student by ID")
        print("4. Update Student Study Hours")
        print("5. Delete Student Record")
        print("6. Back to Main Menu")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            add_student(students)
        elif choice == "2":
            view_students(students)
        elif choice == "3":
            search_student(students)
        elif choice == "4":
            update_student(students)
        elif choice == "5":
            delete_student(students)
        elif choice == "6":
            break
        else:
            print("Invalid choice! Please select 1 to 6.")


# Data Management submenu
def data_management_menu(students):
    while True:
        print("\n--- DATA MANAGEMENT ---")
        print("1. Save Student Data to JSON")
        print("2. Load Student Data from JSON")
        print("3. Export Student Data to CSV")
        print("4. View CSV Dataset using Pandas")
        print("5. View JSON Dataset using Pandas")
        print("6. Back to Main Menu")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            save_json(students)
        elif choice == "2":
            loaded_students = load_json()
            # Keep the records in memory if loading failed
            if loaded_students is not None:
                students[:] = loaded_students
        elif choice == "3":
            export_csv(students)
        elif choice == "4":
            view_csv_dataset()
        elif choice == "5":
            view_json_dataset()
        elif choice == "6":
            break
        else:
            print("Invalid choice! Please select 1 to 6.")


# Data Processing submenu
def data_processing_menu():
    while True:
        print("\n--- DATA PROCESSING ---")
        print("1. Identify and Analyze Duplicate Records")
        print("2. Back to Main Menu")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            remove_duplicates()
        elif choice == "2":
            break
        else:
            print("Invalid choice! Please select 1 or 2.")


# Collect names and hours for the charts
def get_chart_data(students):
    # The ID keeps students with the same name separate
    return pd.DataFrame(
        [
            {
                "name": f"{student.name} ({student.student_id})",
                "total_hours": student.total_hours
            }
            for student in students
            if student.total_hours is not None
        ]
    )


# Student Study Hours - Line Chart
def student_study_hours_line_chart(students):
    df = get_chart_data(students)

    if df.empty:
        print("No complete study-hour records available for the chart.")
        return

    plt.figure(figsize=(9, 5))
    plt.plot(
        df["name"],
        df["total_hours"],
        marker="o",
        color="green",
        linewidth=2,
        label="Study Hours"
    )
    plt.title("Student Study Hours")
    plt.xlabel("Student Names")
    plt.ylabel("Total Study Hours")
    plt.grid(True)
    plt.legend()
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    plt.show()


# Student Study Hours - Bar Chart
def student_study_hours_bar_chart(students):
    df = get_chart_data(students)

    if df.empty:
        print("No complete study-hour records available for the chart.")
        return

    ax = df.plot(
        x="name",
        y="total_hours",
        kind="bar",
        color="skyblue",
        edgecolor="black",
        legend=False,
        figsize=(9, 5)
    )

    plt.title("Student Study Hours")
    plt.xlabel("Student Names")
    plt.ylabel("Total Study Hours")

    for bar in ax.patches:
        height = bar.get_height()
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            height,
            f"{height:g}",
            ha="center",
            va="bottom"
        )

    plt.grid(axis="y")
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    plt.show()


# Student Study Hours - Pie Chart
def student_study_hours_pie_chart(students):
    df = get_chart_data(students)

    if not df.empty:
        df = df[df["total_hours"] > 0]

    if df.empty:
        print("No study hour data available!")
        return

    plt.figure(figsize=(7, 7))
    plt.pie(
        df["total_hours"],
        labels=df["name"],
        autopct="%1.1f%%",
        startangle=90
    )
    plt.title("Student-wise Study Hours Distribution")
    plt.show()


# Data Visualization submenu
def data_visualization_menu(students):
    while True:
        print("\n--- DATA VISUALIZATION ---")
        print("1. Student Study Hours - Line Chart")
        print("2. Student Study Hours - Bar Chart")
        print("3. Student Study Hours - Pie Chart")
        print("4. Back to Main Menu")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            student_study_hours_line_chart(students)
        elif choice == "2":
            student_study_hours_bar_chart(students)
        elif choice == "3":
            student_study_hours_pie_chart(students)
        elif choice == "4":
            break
        else:
            print("Invalid choice! Please select 1 to 4.")


# Class Summary and Reports submenu
def class_reports_menu(students):
    while True:
        print("\n--- CLASS SUMMARY AND REPORTS ---")
        print("1. Display Class Summary")
        print("2. Display Students with Good Study Schedule")
        print("3. Back to Main Menu")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            class_summary(students)
        elif choice == "2":
            good_students(students)
        elif choice == "3":
            break
        else:
            print("Invalid choice! Please select 1 to 3.")


# Main function
def main():
    students = load_json()

    if students is None:
        # Stop so that the damaged file is not overwritten
        print(f"Please fix or rename {JSON_FILE}, then run the program again.")
        return

    while True:
        print("\n" + "=" * 55)
        print("              STUDENT DASHBOARD")
        print("          Student Study Pattern Tracker")
        print("=" * 55)

        print("1. Student Management")
        print("2. Data Management")
        print("3. Data Processing")
        print("4. Data Visualization")
        print("5. Class Summary and Reports")
        print("6. Exit")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            student_management_menu(students)
        elif choice == "2":
            data_management_menu(students)
        elif choice == "3":
            data_processing_menu()
        elif choice == "4":
            data_visualization_menu(students)
        elif choice == "5":
            class_reports_menu(students)
        elif choice == "6":
            print("\nThank you for using Student Dashboard!")
            break
        else:
            print("Invalid choice! Please select 1 to 6.")


# Program execution
if __name__ == "__main__":
    main()