"""队列结构实现栈结构

用两个队列模拟一个栈：
  - push 永远往 qData 尾部追加；
  - pop 时把 qData 中除最后一个之外的元素依次挪到 qHelp，
    此时 qData 里剩下的那个就是「栈顶」，取走它；然后交换两个队列。

关键点：队列的取元素必须用 pop(0)（从头出），不能用不传参的 pop()
（那是从尾部出，是栈的行为），否则整个结构就退化成 LIFO。
"""

class Queue_To_Stack(object):
	"""两个队列实现一个栈结构
	"""
	def __init__(self):

		self.qData = []
		self.qHelp = []

	def push(self, item):
		self.qData.append(item)

	def pop(self):
		if len(self.qData) == 0:
			raise IndexError("The stack is empty!")

		# 把除最后一个以外的元素，按队列规则（从头出）挪到 qHelp
		while len(self.qData) > 1:
			self.qHelp.append(self.qData.pop(0))

		res = self.qData.pop(0)
		self.qData, self.qHelp = self.qHelp, self.qData
		return res

	def peak(self):
		"""查看栈顶元素（不弹出）

		做法与 pop 相同：把前 n-1 个元素挪到 qHelp，栈顶就露在 qData 里；
		区别是取完值后要把它放回 qHelp 的末尾（它在栈里本就是最上面那个），
		再交换两个队列，这样元素一个不少、顺序也不变。
		"""
		if len(self.qData) == 0:
			raise IndexError("The stack is empty!")

		# 把栈顶下面的元素按队列规则挪走
		while len(self.qData) > 1:
			self.qHelp.append(self.qData.pop(0))

		# 此刻 qData 里只剩栈顶
		res = self.qData[0]

		# 把它放回 qHelp 末尾 —— 在栈里它恰好在这些元素之上，顺序得以保持
		self.qHelp.append(self.qData.pop(0))
		self.qData, self.qHelp = self.qHelp, self.qData

		return res

	def isEmpty(self):
		return len(self.qData) == 0


if __name__ == "__main__":
	s = Queue_To_Stack()

	print("── 压入 1,2,3,4,5 ──")
	for i in range(1, 6):
		s.push(i)
	print("  qData =", s.qData, " qHelp =", s.qHelp)

	print("\n── peak() 应返回最后压入的 5 ──")
	print("  peak =", s.peak())
	print("  再 peak 一次仍应是 5 =", s.peak())
	print("  peak 后栈内元素数 =", len(s.qData))

	print("\n── 依次弹出，应为 5,4,3,2,1（后进先出）──")
	out = []
	while not s.isEmpty():
		out.append(s.pop())
	print("  弹出序列 =", out)
	print("  是否后进先出 ✓" if out == [5, 4, 3, 2, 1] else "  ✗ 顺序不对")

	print("\n── 交替压弹 ──")
	s2 = Queue_To_Stack()
	for i in [10, 20, 30]:
		s2.push(i)
		print(f"  push {i}, pop -> {s2.pop()}")

	print("\n── 空栈应报错 ──")
	try:
		s.pop()
	except IndexError as e:
		print(f"  正确捕获：{e}")



	