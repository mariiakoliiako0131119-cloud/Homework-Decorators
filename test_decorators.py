import pytest
from decorators_project.decorators import log_calls, count_calls, validate_types, limit_calls, repeat, measure_time, cache_result, warn_if_slow, validate_result, track_history, require_role, CallStatistics, registry, register
import time

def test_log_calls_positive(capsys):
    @log_calls
    def add(a, b):
        return a + b

    assert add(3,2) == 5
    assert add.__name__ == "add"
    assert capsys.readouterr().out == (
        "Calling add\n"
        "Args: (2, 3)\n"
        "Kwargs: {}\n"
        "Result: 5\n"
    )

def test_log_calls_negative():
    @log_calls
    def add(a, b):
        return a + b

    with pytest.raises(TypeError):
        add(2, "Hello")

def test_count_calls_positive():
    @count_calls
    def hello():
        return "Hello"

    assert hello.call_count == 0
    assert hello() == "hello"
    hello()
    hello()

    assert hello.call_count == 3

def test_count_calls_negative():
    @count_calls
    def divide(a, b):
        return a/b

    with pytest.raises(ZeroDivisionError):
        divide(10,0)

    assert divide.call_count == 1

def test_count_calls_independent():
    @count_calls
    def firs():
        pass

    @count_calls
    def second():
        pass

    firs()
    firs()
    second()

    assert firs.count_calls == 2
    assert second.count_calls == 1

def test_validate_types_positive():
    @validate_types(int, int)
    def add(a, b):
        return a + b

    assert add(2,3) == 5
    assert add.__name__ == "add"

def test_validate_types_negative():
    @validate_types(int, int)
    def add(a, b):
        return a + b

    with pytest.raises(TypeError):
        add("2",3)

    with pytest.raises(TypeError):
        add(2)

    with pytest.raises(TypeError):
        add(True, 3)

def test_limit_calls_positive():
    @limit_calls(2)
    def send_request():
     return "Success"

    assert send_request() == "Success"
    assert send_request() == "Success"

def test_limit_calls_negative():
    @limit_calls(1)
    def send_request():
        return "Success"

    send_request()

    with pytest.raises(RuntimeError):
        send_request()

    with pytest.raises(ValueError):
        limit_calls(0)

    with pytest.raises(ValueError):
        limit_calls(-1)

def test_hello_positive():
    call = []

    @repeat(3)
    def add(a,b):
        call.append(a+b)
        return len(call)

    assert add(2,3) == 3
    assert call == [5, 5, 5]

def test_repeat_negative():
    with pytest.raises(ValueError):
        repeat (0)

    with pytest.raises(ValueError):
        repeat (-1)

def test_slow_operation_positive(capsys):
    @measure_time
    def slow_operation():
        time.sleep(0.2)
        return "Done"

    assert slow_operation() == "Done"
    assert "Time" in capsys.readouterr().out

def test_measure_time_negative(capsys):
    @measure_time
    def divide():
        return 1 / 0

    with pytest.raises(ZeroDivisionError):
        divide()

    assert "Time" in capsys.readouterr().out

def test_square_positive(capsys):
    @cache_result
    def square(x):
        print("Calculating")
        return x * x

    assert square(5) == 25
    assert square(5) == 25
    assert square(6) == 36

    assert capsys.readouterr().out.count("Calculating") == 2

    square.cache_clear()

    assert square(5) == 25
    assert "Calculating" in capsys.readouterr().out

def test_cache_result_negative(capsys):
    @cache_result
    def divide(a,b):
        return a / b

    with pytest.raises(ZeroDivisionError):
        divide(10, 0)

    with pytest.raises(ZeroDivisionError):
        divide(10, 0)

    assert capsys.readouterr().out.count("Calculating") == 2

def test_process_positive(capsys):
    @warn_if_slow(0.5)
    def process():
        time.sleep(0.7)
        return "Done"

    output = capsys.readouterr().out

    assert process() == "Done"
    assert "process" in capsys.readouterr().out

    assert float(output.split()[1]) > 0.5

def test_process_negative(capsys):
    @warn_if_slow(0.5)
    def process():
        time.sleep(0.1)
        return "Done"

    output = capsys.readouterr().out

    assert process() == "Done"
    assert output == ""

def test_validate_result_positive():
    @validate_result(lambda x: x > 0)
    def calculate():
        return 10

    assert calculate() == 10

def test_validate_result_negative():
    @validate_result(lambda x: x > 0)
    def calculate():
        return -10

    with pytest.raises(ValueError):
        calculate()

def test_add_result_positive():
    @track_history
    def add(a, b):
        return a + b

    add(1, 2)
    add(3, 4)

    assert add.history[0]['result'] == 3
    assert add.history[1]['result'] == 7

    assert add.history[0]['args'] == (1, 2)
    assert add.history[1]['args'] == (3, 4)

    assert len(add.history) == 2

def test_track_history_negative():
    @track_history
    def divide(a, b):
        return a / b

    with pytest.raises(ZeroDivisionError):
        divide(10, 0)

    assert divide.history[0] == (10, 0)
    assert divide.history[0]["exception"] == "ZeroDivisionError"

def test_require_role_positive():
    admin = {"name": "Alex", "role": "admin"}

    @require_role("admin")
    def delete_user(user, user_id):
        return f"Deleted {user_id}"

    assert delete_user(admin, 123) == "Deleted 123"

def test_delete_user_negative():
    guest = {"name": "Bob", "role": "guest"}

    @require_role("admin")
    def delete_user(user, user_id):
        return f"Deleted {user_id}"

    with pytest.raises(PermissionError):
        delete_user(guest, 123)

def test_successful_calls():
    @CallStatistics
    def add(a, b):
        return a + b

    assert add(2, 3) == 5
    assert add(4, 5) == 9

    assert add.total_calls == 2
    assert add.successful_calls == 2
    assert add.failed_calls == 0


def test_independent_statistics():
    @CallStatistics
    def add(a, b):
        return a + b

    @CallStatistics
    def multiply(a, b):
        return a * b

    add(2, 3)
    multiply(2, 3)

    assert add.total_calls == 1
    assert multiply.total_calls == 1


def test_time_statistics():
    @CallStatistics
    def slow_function():
        time.sleep(0.1)

    slow_function()

    assert slow_function.last_call_time is not None
    assert slow_function.total_time >= 0.1

def test_register_positive():
    @register("create_user")
    def create_user():
        return "Created"

    assert registry["create_user"] is create_user
    assert create_user() == "Created"


def test_register_another_function_positive():
    @register("delete_user")
    def delete_user():
        return "Deleted"

    assert registry["delete_user"] is delete_user
    assert delete_user() == "Deleted"


def test_duplicate_registration_negative():
    @register("update_user")
    def update_user():
        return "Updated"

    with pytest.raises(ValueError):
        @register("update_user")
        def another_function():
            return "Another"







