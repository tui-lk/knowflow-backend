import sys
from pathlib import Path
import json
def read_text(path):
    with open(path,"r",encoding="utf-8")as f:
        return f.read()

def count_lines(text):
    return len(text.splitlines())

def count_words(text):
    return len(text.split())

def count_chars(text):
    return len(text)

def word_counts(text):
    counts={}
    for word in text.split():
        word=word.strip(".,!?;:\"'()[]{}<>").lower()
        if not word:
            continue
        counts[word]=counts.get(word,0)+1
    return counts

def top_words(text, n=3):
    counts=word_counts(text)
    ordered=sorted(counts.items(),key = lambda x:x[1],reverse=True)
    return ordered[:n]

def main():
    if "--json" in sys.argv:
        args=[a for a in sys.argv[1:] if a != "--json"]
        if len(args)!=1:
            print("用法:python textstat.py [--json] <文件名>")
            sys.exit(1)
        try:
            filename=Path(args[0])
        except IndexError:
            print("用法:python textstat.py [--json] <文件名>。")
            sys.exit(1)
        try:
            text=read_text(filename)
        except FileNotFoundError:
            print(f"找不到文件:{filename}")
            sys.exit(1)
        if not text.strip():
            print(f"文件是空的：{filename}")
            sys.exit(1)
        len_line=count_lines(text)
        len_word=count_words(text)
        len_char=count_chars(text)
        high_frequency=top_words(text)
        result={
            "文件名":args[0],
            "行数":len_line,
            "单词数":len_word,
            "字符数":len_char,
            "高频词及出现次数":high_frequency
        }
        print(json.dumps(result,ensure_ascii=False))

        
    else:
        if len(sys.argv)!=2:
            print("用法:python textstat.py <文件名>")
            sys.exit(1)
        filename=Path(sys.argv[1])
        try:
            text=read_text(filename)
        except FileNotFoundError:
            print(f"找不到文件:{filename}")
            sys.exit(1)
        if not text.strip():
            print(f"文件是空的：{filename}")
            sys.exit(1)
        print(f"行数{count_lines(text)}")
        print(f"单词数{count_words(text)}")
        print(f"字符数{count_chars(text)}")
        print(f"高频词:{top_words(text)}")


if __name__ == "__main__":
    main()