#Zachary Wilson
#CIS261
#VIBE Coding

import csv
import math
import os
import sys
from dataclasses import dataclass, field


DATA_FILE = "student_grades.txt"


def get_letter_grade(average):
    """Return a letter grade based on a numerical average."""
    if average >= 90:
        return "A"
    elif average >= 80:
        return "B"
    elif average >= 70:
        return "C"
    elif average >= 60:
        return "D"
    else:
        return "F"


@dataclass
class Student:
    name: str
    student_id: str
    test_scores: list[float]
    average: float = field(init=False)
    grade: str = field(init=False)

    @property
    def id(self) -> str:
        return self.student_id

    def __post_init__(self):
        if len(self.test_scores) != 3:
            raise ValueError("A student must have exactly three test scores.")
        for score in self.test_scores:
            if (
                isinstance(score, bool)
                or not isinstance(score, (int, float))
                or not 0 <= score <= 100
                or not math.isfinite(score)
            ):
                raise ValueError("Test scores must be between 0 and 100.")

        self.test_scores = [float(score) for score in self.test_scores]
        self.average = sum(self.test_scores) / 3
        self.grade = get_letter_grade(self.average)


def get_valid_score(prompt):
    """Prompt the user until a valid score between 0 and 100 is entered."""
    while True:
        try:
            score = float(input(prompt))
            if 0 <= score <= 100:
                return score
            print("Score must be between 0 and 100.")
        except ValueError:
            print("Invalid input. Please enter a numeric value.")


def add_student(records):
    """Add a student record with exactly three test scores."""
    student_id = input("Enter Student ID: ").strip()
    if student_id in records:
        print("A student with that ID already exists.")
        return

    name = input("Enter Student Name: ").strip()
    scores = [
        get_valid_score(f"  Enter score for Test #{number}: ")
        for number in range(1, 4)
    ]
    records[student_id] = Student(name, student_id, scores)
    print(f"Record added for {name} (ID: {student_id}).")


def display_students(records):
    """Display student records as a formatted table."""
    if not records:
        print("No student records found.")
        return

    headers = ("Student ID", "Name", "Test 1", "Test 2", "Test 3", "Average", "Grade")
    rows = [
        (
            student.student_id,
            student.name,
            *(f"{score:.2f}" for score in student.test_scores),
            f"{student.average:.2f}",
            student.grade,
        )
        for student in records.values()
    ]
    widths = [
        max(len(header), *(len(row[index]) for row in rows))
        for index, header in enumerate(headers)
    ]
    row_format = " | ".join(f"{{:<{width}}}" for width in widths)
    print("\n" + row_format.format(*headers))
    print("-+-".join("-" * width for width in widths))
    for row in rows:
        print(row_format.format(*row))


def display_class_statistics(records):
    """Display the highest, lowest, and mean student averages."""
    if not records:
        print("No student records found.")
        return

    students = list(records.values())
    highest = max(students, key=lambda student: student.average)
    lowest = min(students, key=lambda student: student.average)
    class_average = sum(student.average for student in students) / len(students)
    print(f"Highest average: {highest.average:.2f}% ({highest.name})")
    print(f"Lowest average:  {lowest.average:.2f}% ({lowest.name})")
    print(f"Class average:   {class_average:.2f}%")


def search_student_by_name(records):
    """Find and display students whose names contain the search text."""
    search_text = input("Enter student name to search: ").strip().casefold()
    matches = {
        student_id: data
        for student_id, data in records.items()
        if search_text in data.name.casefold()
    }
    if matches:
        display_students(matches)
    else:
        print("No matching students found.")


def delete_student(records):
    """Remove a student record by ID."""
    student_id = input("Enter Student ID to delete: ").strip()
    if student_id in records:
        removed = records.pop(student_id)
        print(f"Removed record for {removed.name} (ID: {student_id}).")
    else:
        print("Student ID not found.")


def save_student_records(records, file_path=DATA_FILE):
    """Save all student records as pipe-delimited rows."""
    try:
        with open(file_path, "w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file, delimiter="|", lineterminator="\n")
            for student in records.values():
                writer.writerow(
                    (
                        student.name,
                        student.student_id,
                        *(f"{score:.2f}" for score in student.test_scores),
                        f"{student.average:.2f}",
                        student.grade,
                    )
                )
    except OSError as error:
        print(f"Could not save student records: {error}")
        return False

    print(f"Student records saved to {file_path}.")
    return True


def load_student_records(file_path=DATA_FILE):
    """Load pipe-delimited records and verify their calculated fields."""
    try:
        with open(file_path, encoding="utf-8", newline="") as file:
            rows = csv.reader(file, delimiter="|", strict=True)
            records = {}
            for line_number, row in enumerate(rows, start=1):
                if not row:
                    continue
                if len(row) != 7:
                    raise ValueError(
                        f"{file_path} line {line_number} must have seven fields."
                    )

                name, student_id = row[:2]
                if student_id in records:
                    raise ValueError(
                        f"{file_path} contains duplicate ID {student_id}."
                    )
                try:
                    scores = [float(value) for value in row[2:5]]
                    saved_average = float(row[5])
                    student = Student(name, student_id, scores)
                except ValueError as error:
                    raise ValueError(
                        f"{file_path} contains invalid values on line {line_number}."
                    ) from error

                expected_average = float(f"{student.average:.2f}")
                if (
                    not math.isclose(saved_average, expected_average)
                    or row[6] != student.grade
                ):
                    raise ValueError(
                        f"{file_path} contains inconsistent grade data on line "
                        f"{line_number}."
                    )
                records[student_id] = student
    except FileNotFoundError:
        print(f"No saved records found in {file_path}; starting with an empty list.")
        return {}
    except OSError as error:
        raise ValueError(f"Could not read {file_path}: {error}") from error
    except csv.Error as error:
        raise ValueError(f"{file_path} is not a valid pipe-delimited file.") from error
    return records


def get_menu_choice():
    """Read one menu key, recognizing Escape without requiring Enter."""
    prompt = "Choose 1-7, or press ESC to exit: "
    if not sys.stdin.isatty():
        return input(prompt).strip().casefold()

    print(prompt, end="", flush=True)
    if os.name == "nt":
        import msvcrt

        key = msvcrt.getwch()
    else:
        import termios
        import tty

        file_descriptor = sys.stdin.fileno()
        previous_settings = termios.tcgetattr(file_descriptor)
        try:
            tty.setcbreak(file_descriptor)
            key = sys.stdin.read(1)
        finally:
            termios.tcsetattr(
                file_descriptor, termios.TCSADRAIN, previous_settings
            )

    if key == "\x1b":
        print()
        return "esc"
    print(key)
    return key.casefold()


def main():
    try:
        student_records = load_student_records()
    except ValueError as error:
        print(f"Unable to load student records: {error}")
        return

    while True:
        print("\n=== Student Grade Management System ===")
        print("1. Add Student Record")
        print("2. Display All Students")
        print("3. Display Class Statistics")
        print("4. Search Student by Name")
        print("5. Save Student Records")
        print("6. Delete Student Record")
        print("7. Exit")

        choice = get_menu_choice()
        if choice in ("esc", "\x1b", "7"):
            save_student_records(student_records)
            print("Exiting program. Goodbye!")
            break
        elif choice == "1":
            add_student(student_records)
        elif choice == "2":
            display_students(student_records)
        elif choice == "3":
            display_class_statistics(student_records)
        elif choice == "4":
            search_student_by_name(student_records)
        elif choice == "5":
            save_student_records(student_records)
        elif choice == "6":
            delete_student(student_records)
        else:
            print("Invalid choice. Please select a number from 1 to 7, or press ESC.")


if __name__ == "__main__":
    main()
