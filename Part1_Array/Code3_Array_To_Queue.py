"""用数组实现队列结构

环形数组实现：固定容量，first 指向队头，last 指向下一个空位，
两者走到末尾就绕回 0。size 单独记，用来区分「空」和「满」——
因为 first == last 时既可能是空也可能是满。

运行：python Code3_Array_To_Queue.py
"""


class IllegalArgumentError(Exception):
    """参数非法（如容量为负）。"""
    pass


class QueueFullError(Exception):
    """队列已满。"""
    pass


class QueueEmptyError(Exception):
    """队列为空。"""
    pass


class ArrayQueue(object):
    """基于固定长度数组的环形队列。"""

    def __init__(self, initSize):
        if initSize < 0:
            raise IllegalArgumentError("The init size is less than 0")

        self.items = [0] * initSize
        self.size = 0
        self.first = 0
        self.last = 0

    def push(self, item):
        if self.size == len(self.items):
            raise QueueFullError("The queue is full!")

        self.size += 1
        self.items[self.last] = item
        self.last = 0 if self.last == len(self.items) - 1 else self.last + 1

    def pull(self):
        if self.size == 0:
            raise QueueEmptyError("The queue is empty!")

        self.size -= 1
        tmp = self.first
        self.first = 0 if self.first == len(self.items) - 1 else self.first + 1

        return self.items[tmp]

    def peek(self):
        if self.size == 0:
            raise QueueEmptyError("The queue is empty!")

        return self.items[self.first]

    def isEmpty(self):
        return self.size == 0


if __name__ == "__main__":
    q = ArrayQueue(3)
    print("── 初始状态 ──")
    print("isEmpty:", q.isEmpty())

    print("\n── 依次压入 1, 2, 3 ──")
    for v in (1, 2, 3):
        q.push(v)
        print(f"push({v}) → 队头 = {q.peek()}, size = {q.size}")

    print("\n── 尝试再压入（应当报满）──")
    try:
        q.push(4)
    except QueueFullError as e:
        print("QueueFullError:", e)

    print("\n── 依次弹出 ──")
    while not q.isEmpty():
        print(f"pull() → {q.pull()}, 剩余 size = {q.size}")

    print("\n── 尝试再弹出（应当报空）──")
    try:
        q.pull()
    except QueueEmptyError as e:
        print("QueueEmptyError:", e)

    print("\n── 环形复用：弹空后再压入 2 个 ──")
    q.push(7)
    q.push(8)
    print(f"peek() = {q.peek()}, size = {q.size}")
