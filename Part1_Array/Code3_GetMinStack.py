"""实现一个特殊的栈，操作：pop、push、getMin

两种实现，都能 O(1) 拿到最小值，区别在空间与时间的取舍：
  Stack1 —— 同步压入：辅助栈和主栈一样高，压入费时、弹出省时
  Stack2 —— 只在更小时压入：辅助栈更矮，压入省空间、弹出要做判断

运行：python Code3_GetMinStack.py
"""


class StackEmptyError(Exception):
    """栈为空。"""
    pass


class Stack1(object):
    """实现1： 两个栈同步压入和弹出，辅助栈始终和主栈等高。"""

    def __init__(self):
        self.stack = []
        self.help = []

    def isEmpty(self):
        return len(self.stack) == 0

    def push(self, item):
        self.stack.append(item)

        # 辅助栈同步压入「当前最小值」，所以它永远和主栈等高
        if len(self.help) == 0 or self.help[-1] >= item:
            self.help.append(item)
        else:
            self.help.append(self.help[-1])

    def pop(self):
        if self.isEmpty():
            raise StackEmptyError("The Stack is empty!")

        self.help.pop()
        return self.stack.pop()

    def getMin(self):
        if self.isEmpty():
            raise StackEmptyError("The Stack is empty!")
        return self.help[-1]


class Stack2(object):
    """实现2： minStack压入时稍省空间，但是弹出操作稍费时间。"""

    def __init__(self):
        self.stack = []
        self.minStack = []
        self.size = 0

    def isEmpty(self):
        return self.size == 0

    def push(self, item):
        self.stack.append(item)
        self.size += 1

        # 只有「小于等于当前最小」才入辅助栈
        if len(self.minStack) == 0 or self.minStack[-1] >= item:
            self.minStack.append(item)

    def pop(self):
        if self.size == 0:
            raise StackEmptyError("The stack is empty!")

        popVal = self.stack.pop()
        self.size -= 1

        # 弹出值正好是当前最小，辅助栈才跟着弹
        if len(self.minStack) > 0 and popVal == self.minStack[-1]:
            self.minStack.pop()

        return popVal

    def getMin(self):
        if self.size == 0:
            raise StackEmptyError("The stack is empty!")
        return self.minStack[-1]


if __name__ == "__main__":
    data = [3, 1, 4, 1, 5, 9, 2, 6]

    for cls in (Stack1, Stack2):
        print(f"── {cls.__name__} ──")
        s = cls()
        for v in data:
            s.push(v)
            print(f"push({v}) → getMin() = {s.getMin()}")

        print("依次弹出，同时观察 getMin():")
        while not s.isEmpty():
            popped = s.pop()
            rest = s.getMin() if not s.isEmpty() else "（空）"
            print(f"  pop() = {popped}, 剩余最小值 = {rest}")

        try:
            s.getMin()
        except StackEmptyError as e:
            print("StackEmptyError:", e)
        print()
