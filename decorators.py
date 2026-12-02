from functools import wraps
import time

# Задача 19

def log_calls(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        print(f"Calling {func.__name__}")
        print("Args", args)
        print("Kwargs",kwargs)
        result = func(*args, **kwargs)
        print("Result", result)
        return result
    return wrapper

@log_calls
def add(a, b):
    return a + b

add(2, 3)

# Задача 20

def count_calls(func):
    def wrapper():
        wrapper.call_count += 1
        return func()

    wrapper.call_count = 0
    return wrapper


@count_calls
def hello():
    return "Hello"

hello()
hello()
hello()
print(hello.call_count)

# Задача 21

def validate_types(*types):
    def decorator(func):
        @wraps(func)
        def wrapper(*args):
            if len(args) != len(types):
                raise TypeError("Неверное кол-во аргументов")

            for a, t in zip(args, types):
                if type(a) != t:
                    raise TypeError("Неверный тип аргумента")

            return func(*args)
        return wrapper
    return decorator

@validate_types(int, int)
def add(a, b):
    return a + b

print(add(2, 3))
print(add("2", 3))

# Задача 22

def limit_calls(times):
    if times <= 0:
        raise ValueError("Неверный лимит")
    def decorator(func):
        count = 0
        @wraps(func)
        def wrapper():
            nonlocal count
            count += 1
            if count > times:
                raise RuntimeError("Лимит превышен")
            return func()
        return wrapper
    return decorator

@limit_calls(2)
def send_request():
    return "Success"

print(send_request())
print(send_request())
print(send_request())

# Задача 23

def repeat(times):
    if times < 1:
        raise ValueError("Неверный лимит")
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for _ in range(times):
                result = func(*args, **kwargs)
            return result
        return wrapper
    return decorator

@repeat(3)
def hello():
    print("Hello")

hello()

# Задача 24

def measure_time(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            end = time.perf_counter()
            print("Time", end - start)
    return wrapper

@measure_time
def slow_operation():
    time.sleep(0.2)
    return "Done"

print(slow_operation())

# Задача 25
def cache_result(func):
    cache = {}
    @wraps(func)
    def wrapper(*args):
        if args not in cache:
            cache[args] = func(*args)
        return cache[args]

    wrapper.cache_clear = cache.clear
    return wrapper

@cache_result
def square(x):
    print("Calculating")
    return x * x

print(square(5))
print(square(5))
print(square(6))

# Задача 26 Если предыдущии задачи я хоть как то разбираю сама, но не без помощи ИИ, эту я не смогла

# Задача 27
def warn_if_slow(times):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            start = time.perf_counter()
            try:
                result = func(*args, **kwargs)
                return result
            finally:
                end = time.perf_counter()
                fact_time = end - start
                if fact_time > times:
                    print(func.__name__, fact_time)
        return wrapper
    return decorator

@warn_if_slow(0.5)
def process():
    time.sleep(0.7)
    return "Done"

print(process())

# Задача 28
def validate_result(predicate):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            result = func(*args, **kwargs)
            if not predicate(result):
                raise ValueError("Неверный результат")
            return result
        return wrapper
    return decorator

@validate_result(lambda x: x > 0)
def calculate():
    return 10

print(calculate())

# Задача 29
def track_history(func):
    history = []
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            result = func(*args, **kwargs)
            history.append({
                "args": args,
                "kwargs": kwargs,
                "result": result
            })
            return result
        except Exception as e:
            history.append({
                "args": args,
                "kwargs": kwargs,
                "exception": type(e).__name__
            })
            raise
    wrapper.history = history
    return wrapper

@track_history
def add(a, b):
    return a + b

add(1, 2)
add(3, 4)
print(add.history)

# Задача 30
def require_role(role):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            user = args[0]
            if user["role"] != role:
                raise PermissionError("Недостаточно прав")
            return func(*args, **kwargs)
        return wrapper
    return decorator

@require_role("admin")
def delete_user(user, user_id):
    return f"Deleted {user_id}"

admin = {"name": "Alex", "role": "admin"}
guest = {"name": "Bob", "role": "guest"}

print(delete_user(admin, 123))
print(delete_user(guest, 123))

# Задача 31

class CallStatistics:
    def __init__(self, func):
        self.func = func
        self.total_calls = 0
        self.successful_calls = 0
        self.failed_calls = 0
        self.last_call_time = None
        self.total_time = 0

    def __call__(self, *args, **kwargs):
        self.total_calls += 1
        self.last_call_time = time.time()
        start_time = time.perf_counter()

        try:
            result = self.func(*args, **kwargs)
            self.successful_calls += 1
            return result

        except Exception:
            self.failed_calls += 1
            raise

        finally:
            self.total_time += time.perf_counter() - start_time

@CallStatistics
def divide(a, b):
    return a / b

divide(10, 2)

try:
    divide(10, 0)
except ZeroDivisionError:
    pass

print(divide.total_calls)
print(divide.successful_calls)
print(divide.failed_calls)

# Задача 32
registry = {}

def register(name):
    def decorator(func):
        if name in registry:
            raise ValueError(f"Имя {name} уже зарегистрировано")

        registry[name] = func
        return func

    return decorator

@register("create_user")
def create_user():
    return "Created"

@register("delete_user")
def delete_user():
    return "Deleted"


# Я не стала пока отправлять задачи начиная с 33 так как я их не смогла вообще понять даже через ИИ.
