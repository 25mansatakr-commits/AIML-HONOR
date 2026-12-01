import csv
import os


class Emp:
    def __init__(self, filename="employees.csv"):
        self.file = os.path.join(os.path.dirname(os.path.abspath(__file__)), filename)
        self.fields = ["id", "name", "dept", "salary"]

        if not os.path.exists(self.file):
            with open(self.file, "w", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=self.fields)
                writer.writeheader()

    def read(self):
        with open(self.file, "r", newline="") as f:
            return list(csv.DictReader(f))

    def write(self, rows):
        with open(self.file, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=self.fields)
            writer.writeheader()
            writer.writerows(rows)

    def add(self):
        emp_id = input("Enter ID: ").strip()
        rows = self.read()

        for row in rows:
            if row["id"] == emp_id:
                print("ID already exists.")
                return

        name = input("Enter Name: ").strip()
        dept = input("Enter Department: ").strip()
        salary = input("Enter Salary: ").strip()

        if not emp_id or not name:
            print("ID and name cannot be empty.")
            return

        try:
            if float(salary) < 0:
                print("Salary cannot be negative.")
                return
        except ValueError:
            print("Enter a valid salary.")
            return

        rows.append({
            "id": emp_id,
            "name": name,
            "dept": dept,
            "salary": salary
        })
        self.write(rows)
        print("Record added successfully.")

    def display(self):
        rows = self.read()

        if not rows:
            print("No records available.")
            return

        print("\nEmployee Details:")
        for row in rows:
            print(
                f"ID: {row['id']} | Name: {row['name']} | "
                f"Department: {row['dept']} | Salary: {row['salary']}"
            )

    def search(self):
        emp_id = input("Enter ID to search: ").strip()

        for row in self.read():
            if row["id"] == emp_id:
                print("Record found:", row)
                return

        print("Record not found.")

    def update(self):
        emp_id = input("Enter ID to update: ").strip()
        rows = self.read()

        for row in rows:
            if row["id"] == emp_id:
                print("Press Enter to keep the old value.")
                name = input("New Name: ").strip()
                dept = input("New Department: ").strip()
                salary = input("New Salary: ").strip()

                if name:
                    row["name"] = name
                if dept:
                    row["dept"] = dept
                if salary:
                    try:
                        if float(salary) < 0:
                            print("Salary cannot be negative.")
                            return
                    except ValueError:
                        print("Enter a valid salary.")
                        return
                    row["salary"] = salary

                self.write(rows)
                print("Record updated successfully.")
                return

        print("Employee ID not found.")

    def delete(self):
        emp_id = input("Enter ID to delete: ").strip()
        rows = self.read()
        new_rows = []

        for row in rows:
            if row["id"] != emp_id:
                new_rows.append(row)

        if len(new_rows) == len(rows):
            print("Employee ID not found.")
        else:
            self.write(new_rows)
            print("Record deleted successfully.")


def main():
    emp = Emp()

    while True:
        print("\n--- EMPLOYEE MANAGEMENT SYSTEM ---")
        print("1. Add Employee")
        print("2. Display Employees")
        print("3. Search Employee")
        print("4. Update Employee")
        print("5. Delete Employee")
        print("6. Exit")

        choice = input("Enter your choice: ").strip()

        try:
            if choice == "1":
                emp.add()
            elif choice == "2":
                emp.display()
            elif choice == "3":
                emp.search()
            elif choice == "4":
                emp.update()
            elif choice == "5":
                emp.delete()
            elif choice == "6":
                print("Program ended.")
                break
            else:
                print("Invalid choice.")
        except OSError as error:
            print("File error:", error)


if __name__ == "__main__":
    main()
