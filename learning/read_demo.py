import sys
from pathlib import Path
if len(sys.argv)!=2:
    print("用法:python read_demo.py <文件名>")
    sys.exit(1)

filename=sys.argv[1]
path=Path(filename)
print(f"参数拿到的字符串:{filename!r}")
print(f"转换成路径{path}")
print(f"存在吗:{path.exists()}")
if not path.exists():
    print(f"找不到文件:{path}")
    sys.exit(1)
text=path.read_text(encoding="utf-8")
print(f"一共{len(text)}个字符")
print("前50个字符")
print(text[:50])