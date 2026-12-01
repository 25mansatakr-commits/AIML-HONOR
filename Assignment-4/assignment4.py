import pandas as pd
import os

class Employee:
    def __init__(self, file_name="employees.csv"):
        self.file_name = os.path.join(os.path.dirname(__file__), file_name)

        if not os.path.exists(self.file_name):
            data = pd.DataFrame(columns=["id", "name", "dept", "salary"])
            data.to_csv(self.file_name, index=False)

    def add_employee(self):
        try:
            emp_id = int(input("Enter employee ID: "))
            data = pd.read_csv(self.file_name)

            if emp_id in data["id"].values:
                print("Employee ID already exists.")
                return

            name = input("Enter employee name: ").strip()
            dept = input("Enter department: ").strip()
            salary = float(input("Enter salary: "))

            if not name or not dept or salary < 0:
                print("Enter valid employee details.")
                return

            new_row = pd.DataFrame(
                [[emp_id, name, dept, salary]],
                columns=["id", "name", "dept", "salary"]
            )
            data = pd.concat([data, new_row], ignore_index=True)
            data.to_csv(self.file_name, index=False)
            print("Employee added successfully.")

        except ValueError:
            print("Enter a valid ID and salary.")
        except (OSError, pd.errors.ParserError) as err:
            print("File error:", err)

    def display_employees(self):
        try:
            data = pd.read_csv(self.file_name)

            if data.empty:
                print("No employee records found.")
            else:
                print("\nEmployee Records:")
                print(data.to_string(index=False))

        except (OSError, pd.errors.ParserError) as err:
            print("File error:", err)

    def search_employee(self):
        try:
            emp_id = int(input("Enter employee ID to search: "))
            data = pd.read_csv(self.file_name)
            result = data[data["id"] == emp_id]

            if result.empty:
                print("Employee not found.")
            else:
                print(result.to_string(index=False))

        except ValueError:
            print("Employee ID must be a number.")
        except (OSError, pd.errors.ParserError) as err:
            print("File error:", err)

    def update_employee(self):
        try:
            emp_id = int(input("Enter employee ID to update: "))
            data = pd.read_csv(self.file_name)
            index = data.index[data["id"] == emp_id].tolist()

            if not index:
                print("Employee not found.")
                return

            i = index[0]
            print("Press Enter to keep the existing value.")

            name = input(f"Name [{data.at[i, 'name']}]: ").strip()
            dept = input(f"Department [{data.at[i, 'dept']}]: ").strip()
            salary = input(f"Salary [{data.at[i, 'salary']}]: ").strip()

            if name:
                data.at[i, "name"] = name
            if dept:
                data.at[i, "dept"] = dept
            if salary:
                new_salary = float(salary)
                if new_salary < 0:
                    print("Salary cannot be negative.")
                    return
                data.at[i, "salary"] = new_salary

            data.to_csv(self.file_name, index=False)
            print("Employee updated successfully.")

        except ValueError:
            print("Enter a valid employee ID and salary.")
        except (OSError, pd.errors.ParserError) as err:
            print("File error:", err)

    def delete_employee(self):
        try:
            emp_id = int(input("Enter employee ID to delete: "))
            data = pd.read_csv(self.file_name)
            updated_data = data[data["id"] != emp_id]

            if len(updated_data) == len(data):
                print("Employee not found.")
                return

            updated_data.to_csv(self.file_name, index=False)
            print("Employee deleted successfully.")

        except ValueError:
            print("Employee ID must be a number.")
        except (OSError, pd.errors.ParserError) as err:
            print("File error:", err)


def main():
    emp = Employee()

    while True:
        print("\n--- EMPLOYEE RECORD MENU ---")
        print("1. Add Employee")
        print("2. Display Employees")
        print("3. Search Employee")
        print("4. Update Employee")
        print("5. Delete Employee")
        print("6. Exit")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            emp.add_employee()
        elif choice == "2":
            emp.display_employees()
        elif choice == "3":
            emp.search_employee()
        elif choice == "4":
            emp.update_employee()
        elif choice == "5":
            emp.delete_employee()
        elif choice == "6":
            print("Program ended.")
            break
        else:
            print("Invalid choice. Please select 1 to 6.")


if __name__ == "__main__":
    main()
