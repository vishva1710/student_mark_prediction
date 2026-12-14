import json
from loader import read, clean
from analysis import analyze, Student, TopperStudent
from charts import dashboard
from loader import SUBJECTS


def menu(df):
    while True:
        print(
            "\n1. Find a student\n2. Show top 10\n3. Count students by department\n0. Exit"
        )
        choice = input("Enter your choice: ").strip()
        if choice == "0":
            break
        elif choice == "1":
            key = input("Student ID: ").strip().upper()
            rows = df[df.Student_ID == key]
            if rows.empty:
                print("Student ID not found. Try again.")
                continue
            row = rows.iloc[0]
            marks = row[list(SUBJECTS)]
            if key in df.head(10).Student_ID.values:
                student = TopperStudent(row.Name, marks)
            else:
                student = Student(row.Name, marks)
            print(student.name, row.Department)
            print(marks.to_string())
            print("Average:", row.Average, "Grade:", row.Grade, "Result:", row.Result)
            print("Remark:", student.get_remark())
        elif choice == "2":
            columns = ["Student_ID", "Name", "Department", "Total", "Average"]
            print(df[columns].head(10).to_string(index=False))
        elif choice == "3":
            print(df.Department.value_counts())
        else:
            print("Choose 0, 1, 2 or 3.")


def main():
    raw = read("csv files/student_performance.csv", students=True)
    departments = read("csv files/department_info.csv")
    df, flags = clean(raw, departments)
    stats = analyze(df)
    stats["iqr_flags_before_treatment"] = flags
    stats["duplicates_removed"] = len(raw) - len(df)

    print(df.head(), df.tail(), sep="\n")
    df.info()
    print(df.describe())
    for stage, data in [("before", raw), ("after", df)]:
        stats[stage] = {
            "shape": data.shape,
            "missing": data.isna().sum().to_dict(),
            "unique": data.nunique().to_dict(),
            "types": data.dtypes.astype(str).to_dict(),
        }

    df.to_csv("csv files/cleaned_students.csv", index=False)
    with open("summary.json", "w") as file:
        json.dump(stats, file, indent=2, allow_nan=False)
    dashboard(df)
    menu(df)


if __name__ == "__main__":
    main()
