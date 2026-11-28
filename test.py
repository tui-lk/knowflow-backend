class Baobao:
    def __init__(self, name, age):
        self.name=name
        self.age=age

    def missing():
        print("想老公了")

    def __str__(self):
        return f"香香小宝宝:{self.name}"



lucky=Baobao("wife",18)
print(lucky)
Baobao.missing()

class Cat:
    """表示一只猫的类。"""

    def __init__(self, name, age=1, color="未知"):
        self.name = name
        self.age = age
        self.color = color

    def meow(self):
        print(f"{self.name} 喵喵叫！")

    def eat(self, food):
        print(f"{self.name} 正在吃{food}。")

    def __str__(self):
        return f"猫：{self.name}，{self.age}岁，颜色：{self.color}"


# 使用示例
cat = Cat("咪咪", 2, "橘色")
print(cat)
cat.meow()
cat.eat("鱼")
