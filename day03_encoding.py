from pathlib import Path
with open("plain.txt","w",encoding="utf-8")as f:
    f.write('{"a":1}')
with open("bom.txt","w",encoding="utf-8-sig")as f:
    f.write('{"a":1}')
with open("gbk.txt","w",encoding="gbk")as f:
    try:
        f.write("乐琪")
    except UnicodeDecodeError as e:
        raise UnicodeDecodeError from e("编码类型错误")
for name in["plain.txt","bom.txt","gbk.txt"]:
    p = Path(name)
    print("=====",name)
    print("bytes:",p.read_bytes()[:6])
    for enc in["utf-8","utf-8-sig"]:
        try:
            print(enc,"->",repr(p.read_text(encoding=enc)))
        except UnicodeDecodeError as e:
            print(enc,"失败",type(e).__name__,e)
