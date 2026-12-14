from .strings import count_words

def summary(text):
    return f"一共有{count_words(text)}个词"

if __name__=="__main__":
    print(summary("hello world pkg"))