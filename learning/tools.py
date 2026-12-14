def add(a,b):
    return a+b
def averge(*num):
    try:
        return sum(*num)
    except TypeError:
        print("请输入正确的数据")
    