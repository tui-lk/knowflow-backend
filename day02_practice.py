#day2_practice
def is_even(n):
    if n%2==0:
        return True
    else:
        return False

def average(nums):
    if not nums:
        return None
    else:
        return sum(nums)/len(nums)

def count_words(text):
    words=text.split()
    d={}
    for word in words:
        d[word]=d.get(word,0)+1
    return d

def save_fruits():
    fruits=["苹果","香蕉","橙子"]
    with open("fruits.txt","w",encoding="utf-8")as f:
        for fruit in fruits:
            print(fruit,file=f)

def load_fruits():
    with open("fruits.txt","r",encoding="utf-8")as f:
        lines=[line.strip() for line in f]
    return lines

def ask_int(prompt="请输入一个整数:"):
    while True:
        try:
            num=int(input(prompt))
            return f"{num}的平方是{num**2}"
        except ValueError:
            print ("请重新输入一个整数")

def main():
    for num in range(1,21):
        num1=is_even(num)
        if num1:
            print(num)
    print(average([1,2,3]))
    print(average([]))
    print(count_words("hello word hello"))
    save_fruits()
    print(load_fruits())
    print(ask_int())

if __name__=="__main__":
    main()