"""使用栈结构实现一个队列结构：栈转换成队列"""

class Stack_To_Queue(object):
	"""两个栈结构实现队列
		
		栈结构：先进后出
		队列结构：先进先出
	"""
	def __init__(self):
		self.stack = []
		self.help = []

	def push(self, item):

		self.stack.append(item)

	def pop(self):

		if len(self.stack) == 0 and len(self.help) == 0:
			raise Exception("The queue is empty")

		if len(self.help) == 0:
			while len(self.stack) != 0:
				self.help.append(self.stack.pop(-1))

		return self.help.pop(-1)

	def peak(self):

		# 注意：这里必须是 and 不是 or。
		# 用 or 的话，只要 help 为空（还没倒过一次）就抛异常，
		# 但此时 stack 里有元素，队列并不是空的。
		if len(self.stack) == 0 and len(self.help) == 0:
			raise Exception("The queue is empty")

		if len(self.help) == 0:
			while len(self.stack) != 0:
				self.help.append(self.stack.pop(-1))

		return self.help[-1]


if __name__ == "__main__":
	q = Stack_To_Queue()

	print("── 入队 1,2,3,4,5 ──")
	for i in range(1, 6):
		q.push(i)
	print("  入队完成，stack =", q.stack, " help =", q.help)

	print("\n── peak() 应返回最早入队的 1 ──")
	print("  peak =", q.peak())
	print("  再 peak 一次仍应是 1 =", q.peak())

	print("\n── 依次出队，应为 1,2,3,4,5 ──")
	out = []
	while q.stack or q.help:
		out.append(q.pop())
	print("  出队序列 =", out)
	print("  是否先进先出 ✓" if out == [1, 2, 3, 4, 5] else "  ✗ 顺序不对")

	print("\n── 混着推进推出（每隔一次入队就出一个）──")
	q2 = Stack_To_Queue()
	for i in range(1, 4):
		q2.push(i)
		print(f"  push {i} 后 pop = {q2.pop()}")

	print("\n── 空队列取元素应报错 ──")
	try:
		q.pop()
	except Exception as e:
		print(f"  正确捕获：{e}")





