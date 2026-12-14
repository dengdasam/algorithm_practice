"""用数组实现栈结构

两个版本：
  Stack       —— 基于 Python list，自动扩容，日常直接用这个
  ArrayStack  —— 固定长度数组 + 手动 size 计数，用来体会「栈的底层长什么样」

运行：python Code3_Array_To_Stack.py
"""


class IllegalArgumentError(Exception):
    """参数非法（如容量为负）。"""
    pass


class StackFullError(Exception):
    """栈已满。"""
    pass


class StackEmptyError(Exception):
    """栈为空。"""
    pass


class Stack(object):
    """基于 list 的栈：容量自动增长。"""

    def __init__(self):
        self.items = list()

    def push(self, item):
        self.items.append(item)

    def pop(self):
        if self.empty():
            raise StackEmptyError("The stack is empty!")
        return self.items.pop()

    def clear(self):
        del self.items[:]

    def empty(self):
        return len(self.items) == 0

    # 注意：这里不能叫 size() 同时又用 self.size 存长度，
    # 属性与方法同名会互相遮蔽。length 是更清楚的名字。
    def length(self):
        return len(self.items)

    def peek(self):
        if self.empty():
            return None
        return self.items[-1]


class ArrayStack(object):
    """固定长度数组实现的栈：手动维护 size 指针。"""

    def __init__(self, initSize):
        if initSize < 0:
            raise IllegalArgumentError("The init size is less than 0!")

        self.items = [0] * initSize
        self.size = 0

    def push(self, item):
        if self.size == len(self.items):
            raise StackFullError("The stack is full!")

        self.items[self.size] = item
        self.size += 1

    def pop(self):
        if self.size == 0:
            raise StackEmptyError("The stack is empty!")

        self.size -= 1
        return self.items[self.size]

    def peek(self):
        if self.size == 0:
            return None
        return self.items[self.size - 1]

    def empty(self):
        return self.size == 0


if __name__ == "__main__":
    print("── Stack（list 实现）──")
    s = Stack()
    for v in (1, 2, 3):
        s.push(v)
        print(f"push({v}) → 栈顶 = {s.peek()}, 长度 = {s.length()}")

    print("依次弹出:", [s.pop() for _ in range(3)])
    print("弹出后 empty():", s.empty())
    try:
        s.pop()
    except StackEmptyError as e:
        print("StackEmptyError:", e)

    print("\n── ArrayStack（固定容量 3）──")
    a = ArrayStack(3)
    for v in ("A", "B", "C"):
        a.push(v)
        print(f"push({v}) → 栈顶 = {a.peek()}, size = {a.size}")

    try:
        a.push("D")
    except StackFullError as e:
        print("StackFullError:", e)

    print("依次弹出:", [a.pop() for _ in range(3)])
    print("弹出后 empty():", a.empty())
