"""猫狗队列

	左程云<程序员代码面试指南> 第10页
"""
class Pet(object):

	def __init__(self, typeName):
		self.typeName = typeName

	def getPetType(self):
		return self.typeName

class Dog(Pet):

	def __init__(self):
		super(Dog, self).__init__("Dog")

class Cat(Pet):

	def __init__(self):
		super(Cat, self).__init__("Cat")

#########################################
"""解决方法：定义一个新的类给每一个实例盖上一个时间戳"""
class PetEnterQueue(object):

	def __init__(self, pet, count):

		self.pet = pet
		self.count = count

	def getPet(self):
		return self.pet

	def getCount(self):
		return self.count

	def getEnterPetType(self):
		return self.pet.getPetType()

                                                                                         
class CatDogQueue(object):

	def __init__(self):
		self.qCat = []
		self.qDog = []
		self.count = 0

	def add(self, pet):
		if pet.getPetType() == "Dog":
			self.count += 1
			self.qDog.append(PetEnterQueue(pet, self.count))
		elif pet.getPetType() == "Cat":
			self.count += 1
			self.qCat.append(PetEnterQueue(pet, self.count))
		else:
			raise TypeError("Not Cat Or Dog!")

	def isEmpty(self):
		return len(self.qCat) == 0 and len(self.qDog) == 0

	def isDogEmpty(self):
		return len(self.qDog) == 0

	def isCatEmpty(self):
		return len(self.qCat) == 0

	def pollAll(self):
		if not self.isDogEmpty() and not self.isCatEmpty():
			if self.qCat[0].getCount() < self.qDog[0].getCount():
				return self.qCat.pop(0).getPet()
			else:
				return self.qDog.pop(0).getPet()
		elif not self.isDogEmpty():
			return self.qDog.pop(0).getPet()
		elif not self.isCatEmpty():
			return self.qCat.pop(0).getPet()
		else:
			raise IndexError("The queue is empty!")

	def pollDog(self):
		if not self.isDogEmpty():
			return self.qDog.pop(0).getPet()
		else:
			raise IndexError("The dog queue is empty!")

	def pollCat(self):
		if not self.isCatEmpty():
			return self.qCat.pop(0).getPet()
		else:
			raise IndexError("The cat queue is empty!")


if __name__ == "__main__":
	q = CatDogQueue()

	print("── 依次入队：狗 猫 狗 猫 狗 ──")
	order = [Dog(), Cat(), Dog(), Cat(), Dog()]
	for i, pet in enumerate(order, 1):
		q.add(pet)
		print(f"  {i}. 入队 {pet.getPetType()}")

	print(f"\n  cat 队列时间戳 = {[c.getCount() for c in q.qCat]}")
	print(f"  dog 队列时间戳 = {[c.getCount() for c in q.qDog]}")

	print("\n── pollAll() 应按入队顺序全部取出 ──")
	got = []
	while not q.isEmpty():
		got.append(q.pollAll().getPetType())
	print("  " + " -> ".join(got))
	print("  是否保持入队顺序：",
		  "✓" if got == ["Dog", "Cat", "Dog", "Cat", "Dog"] else "✗")

	print("\n── 再建一个队列，验证 pollDog / pollCat 各自独立 ──")
	q2 = CatDogQueue()
	for pet in [Cat(), Dog(), Cat(), Dog(), Cat()]:
		q2.add(pet)

	print(f"  入队 5 只：Cat,Dog,Cat,Dog,Cat")
	cat_order = []
	while not q2.isCatEmpty():
		cat_order.append(q2.pollCat().getPetType())
	print(f"  只取猫：{len(cat_order)} 只 -> {cat_order}")
	print(f"  取完后 isDogEmpty = {q2.isDogEmpty()}（狗还没动）")

	dog_order = []
	while not q2.isDogEmpty():
		dog_order.append(q2.pollDog().getPetType())
	print(f"  再取狗：{len(dog_order)} 只 -> {dog_order}")
	print(f"  取完是否全空 = {q2.isEmpty()}")

	print("\n── 异常情况 ──")
	try:
		q.pollCat()
	except IndexError as e:
		print(f"  空队列取猫：{e}")
	try:
		q.add(Pet("Pig"))
	except TypeError as e:
		print(f"  放入非猫非狗：{e}")




