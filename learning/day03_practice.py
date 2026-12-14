from pathlib import Path

class ReadError(Exception):
    pass

class FileMissingError(ReadError):
    pass

class NotAFileError(ReadError):
    pass

class EmptyFileError(ReadError):
    pass

def parse_score(raw):
    try:
        score=int(raw)
    except ValueError as e:
        raise ValueError(f"分数必须是整数,收到{raw!r}") from e
    if not 0 <= score <= 100:
        raise ValueError(f"数字应在0~100之间,收到数字{score!r}")
    return score

def read_text_safe(path):
    p=Path(path)
    if p.is_dir():
        raise NotAFileError(f"这是个目录:{p}")
    if not p.exists():
        raise FileMissingError(f"找不到该文件:{p}")
    text=p.read_text(encoding="utf-8")
    if text=="":
        raise EmptyFileError(f"该文件为空:{p}")
    return text
    

if __name__=="__main__":
    print("----")
    files = ["fruits.txt","没有这个文件.txt","E:/python学习","empty.txt"]
    for file in files:
        try:
            print(read_text_safe(file))
        except ReadError as e:
            print(type(e).__name__,"|",e)
    
    
