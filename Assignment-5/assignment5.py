from functools import wraps

def show_result(task_name):
    def decorate(function):
        @wraps(function)
        def run(*args, **kwargs):
            print("\n" + "-" * 40)
            print("Task:", task_name)

            if args:
                print("Arguments:", args)
            if kwargs:
                print("Extra values:", kwargs)

            try:
                answer = function(*args, **kwargs)
                print("Result:", answer)
                return answer
            except Exception as error:
                print("Error:", error)
                raise
            finally:
                print("-" * 40)

        return run
    return decorate


@show_result("Addition")
def add(a, b):
    return a + b


@show_result("Multiplication")
def multiply(a, b):
    return a * b


@show_result("Joining two strings")
def join_words(first, second):
    return first + " " + second


@show_result("Division")
def divide(a, b):
    if b == 0:
        raise ValueError("Cannot divide by zero.")
    return a / b


@show_result("Calculation")
def calculate(x, y, z):
    return (x + y) * z - x


def main():
    add(8, 5)
    multiply(4, 7)
    join_words("Good", "Morning")
    divide(20, 4)
    calculate(3, 6, 2)

    try:
        divide(10, 0)
    except ValueError:
        print("The division error was handled in main().")


if __name__ == "__main__":
    main()
