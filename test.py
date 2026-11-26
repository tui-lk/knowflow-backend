def save_fruits():
    fruits=["苹果","香蕉","橙子"]
    with open("fruits.txt","w",encoding="utf-8")as f:
        for fruit in fruits:
            print(fruit,file=f)

def load_fruits():
    with open("fruits.txt","r",encoding="utf-8")as f:
        lines=f.readlines()
    return lines
save_fruits()
print(load_fruits())