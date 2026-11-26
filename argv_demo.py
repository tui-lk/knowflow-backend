import sys
if len(sys.argv)!=3:
    print("用法:python argv_demo.py <数字1> <数字2>")
    sys.exit(1)
try:
    a=int(sys.argv[1])
    b=int(sys.argv[2])
except ValueError:
    print(f"两个参数都必须是整数，收到：{sys.argv[1]!r} 和 {sys.argv[2]!r}")
    sys.exit(1)
print(a+b)