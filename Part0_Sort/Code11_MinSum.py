"""给定一个数组1，3，2，4，3，计算所有小和
"""
import random
import copy

def minSum(arr):
	if arr == None or len(arr) < 2:
		return 0

	return subMergeSort(arr, 0, len(arr)-1)

def subMergeSort(arr, l, r):
	if l >= r: return 0
	mid = l + (r-l)//2
	return subMergeSort(arr, l, mid) + subMergeSort(arr, mid+1, r) + merge(arr, l, mid, r)

def merge(arr, l, mid, r):
	res = 0

	p1, p2 = l, mid+1
	helpArr = []

	while p1 <= mid and p2 <= r:
		if arr[p1] < arr[p2]:
			# 两半各自已递归排好序，故右半区从 p2 起是「剩余元素的最小值」。
			# arr[p1] 比 arr[p2] 还小，就必然比 p2..r 这 (r-p2+1) 个数都小，
			# 于是这 (r-p2+1) 个小和全部由 arr[p1] 贡献，一次乘法算完即可——
			# 这正是小和问题能做到 O(n log n) 而不是 O(n²) 的关键。
			# 反之 arr[p1] >= arr[p2] 时右半区不贡献，交给右半区递归自己算。
			res += arr[p1] * (r-p2+1)
			helpArr.append(arr[p1]); p1+=1
		else:
			helpArr.append(arr[p2]); p2+=1

	while p1 <= mid:
		helpArr.append(arr[p1]); p1+=1
	while p2 <= r:
		helpArr.append(arr[p2]); p2+=1

	for i in range(len(helpArr)):
		arr[l+i] = helpArr[i]

	return res


def comparator(arr):
	# 原写法是 and，但 arr 为 None 时 len(None) 会先抛 TypeError；
	# 且空数组 / 单元素时因 arr != None 而跳过返回，靠后面的空循环才碰巧得 0。
	# 与 minSum 的入口判断保持一致，改为 or。
	if arr == None or len(arr) < 2:
		return 0
	
	res = 0
	for i in range(1, len(arr)):
		for j in range(i):
			res += arr[j] if arr[j] < arr[i] else 0

	return res

def generateRandomArray(maxLen, maxVal):
	arr = []
	length = int(maxLen * random.random() + 1)
	for _ in  range(length):
		arr.append(int(maxVal * random.random() + 1))
	return arr



if __name__ == '__main__':
	interNum = 5000
	maxLen = 100
	maxVal = 100
	succeed = True

	while interNum > 0:
		interNum -= 1

		arr = generateRandomArray(maxLen, maxVal)
		arrCopy = copy.copy(arr)

		if comparator(arr) != minSum(arrCopy):
			succeed = False
			break
	print(arrCopy)

	print('nice!' if succeed == True else 'Fucking Fucked!')