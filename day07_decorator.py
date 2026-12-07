import functools
import time

def time_count(f):
    @functools.wraps(f)
    def wrapper(*args, **kwargs):
        start_time=time.perf_counter()
        r = f(*args, **kwargs)
        finish_tiem=time.perf_counter()
        cost = finish_tiem-start_time
        print (f"该函数花了{cost}秒")
        return r
    return wrapper

@time_count
def slow_add(a,b):
    time.sleep(0.5)
    return a + b

print(slow_add(2,3))
print(slow_add.__name__)