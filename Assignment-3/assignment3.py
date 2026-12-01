    import mysql.connector
from getpass import getpass


class Emp:
    DB_NAME = "employee_db"

    def __init__(self, host="localhost", user="root", password=""):
        temp = mysql.connector.connect(
            host=host,
            user=user,
            password=password
        )
        cur = temp.cursor()
        cur.execute(f"CREATE DATABASE IF NOT EXISTS {self.DB_NAME}")
        cur.close()
        temp.close()

        self.conn = mysql.connector.connect(
            host=host,
            user=user,
            password=password,
            database=self.DB_NAME
        )
        self.cur = self.conn.cursor(dictionary=True)

        self.cur.execute("""
            CREATE TABLE IF NOT EXISTS employees (
                id INT PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                dept VARCHAR(60) NOT NULL,
                salary DECIMAL(10, 2) NOT NULL
            )
        """)
        self.conn.commit()

    def add(self):
        try:
            emp_id = int(input("Enter employee ID: "))
            name = input("Enter name: ").strip()
            dept = input("Enter department: ").strip()
            salary = float(input("Enter salary: "))

            if not name or not dept or salary < 0:
                print("Enter valid employee details.")
                return

            sql = "INSERT INTO employees (id, name, dept, salary) VALUES (%s, %s, %s, %s)"
            self.cur.execute(sql, (emp_id, name, dept, salary))
            self.conn.commit()
            print("Employee added successfully.")

        except ValueError:
            print("ID must be an integer and salary must be a number.")
        except mysql.connector.IntegrityError:
            self.conn.rollback()
            print("This employee ID already exists.")
        except mysql.connector.Error as err:
            self.conn.rollback()
            print("Database error:", err)

    def display(self):
        try:
            self.cur.execute("SELECT * FROM employees ORDER BY id")
            rows = self.cur.fetchall()

            if not rows:
                print("No employee records found.")
                return

            print("\\nID\\tName\\t\\tDepartment\\tSalary")
            print("-" * 55)
            for row in rows:
                print(
                    f"{row['id']}\\t{row['name']}\\t"
                    f"{row['dept']}\\t\\t{row['salary']}"
                )
        except mysql.connector.Error as err:
            print("Database error:", err)

    def search(self):
        try:
            emp_id = int(input("Enter employee ID to search: "))
            self.cur.execute("SELECT * FROM employees WHERE id = %s", (emp_id,))
            row = self.cur.fetchone()

            if row:
                print("Employee found:", row)
            else:
                print("Employee ID not found.")
        except ValueError:
            print("Employee ID must be an integer.")
        except mysql.connector.Error as err:
            print("Database error:", err)

    def update(self):
        try:
            emp_id = int(input("Enter employee ID to update: "))
            self.cur.execute("SELECT * FROM employees WHERE id = %s", (emp_id,))
            row = self.cur.fetchone()

            if not row:
                print("Employee ID not found.")
                return

            print("Press Enter to keep the current value.")
            name = input(f"Name [{row['name']}]: ").strip() or row["name"]
            dept = input(f"Department [{row['dept']}]: ").strip() or row["dept"]
            salary_text = input(f"Salary [{row['salary']}]: ").strip()
            salary = float(salary_text) if salary_text else row["salary"]

            if salary < 0:
                print("Salary cannot be negative.")
                return

            sql = "UPDATE employees SET name=%s, dept=%s, salary=%s WHERE id=%s"
            self.cur.execute(sql, (name, dept, salary, emp_id))
            self.conn.commit()
            print("Employee updated successfully.")

        except ValueError:
            print("Enter a valid employee ID and salary.")
        except mysql.connector.Error as err:
            self.conn.rollback()
            print("Database error:", err)

    def delete(self):
        try:
            emp_id = int(input("Enter employee ID to delete: "))
            self.cur.execute("SELECT id FROM employees WHERE id = %s", (emp_id,))

            if not self.cur.fetchone():
                print("Employee ID not found.")
                return

            confirm = input("Are you sure you want to delete? (y/n): ").strip().lower()
            if confirm == "y":
                self.cur.execute("DELETE FROM employees WHERE id = %s", (emp_id,))
                self.conn.commit()
                print("Employee deleted successfully.")
            else:
                print("Delete cancelled.")

        except ValueError:
            print("Employee ID must be an integer.")
        except mysql.connector.Error as err:
            self.conn.rollback()
            print("Database error:", err)

    def close(self):
        self.cur.close()
        self.conn.close()


def main():
    print("Connect to MySQL")
    host = input("Host [localhost]: ").strip() or "localhost"
    user = input("Username [root]: ").strip() or "root"
    password = getpass("MySQL password (leave blank if none): ")

    try:
        emp = Emp(host, user, password)

        while True:
            print("\\n--- EMPLOYEE DATABASE MENU ---")
            print("1. Add employee")
            print("2. Display employees")
            print("3. Search employee")
            print("4. Update employee")
            print("5. Delete employee")
            print("6. Exit")

            choice = input("Enter your choice: ").strip()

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
                print("Invalid choice. Select 1 to 6.")

        emp.close()

    except mysql.connector.Error as err:
        print("Could not connect to MySQL:", err)
        print("Check that MySQL Server is running and your login details are correct.")


if __name__ == "__main__":
    main()
