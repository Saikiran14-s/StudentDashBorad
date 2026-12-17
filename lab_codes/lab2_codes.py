# Transformation 1: Square of numbers

numbers = [1, 2, 3, 4, 5]

# Using loop
squares1 = []
for n in numbers:
    squares1.append(n * n)

# Using list comprehension
squares2 = [n * n for n in numbers]

print("Loop Output:", squares1)
print("Comprehension Output:", squares2)

# Verify output
print("Match:", squares1 == squares2)


# Transformation 2: Filter even numbers

# Using loop
even1 = []
for n in numbers:
    if n % 2 == 0:
        even1.append(n)

# Using list comprehension
even2 = [n for n in numbers if n % 2 == 0]

print("Loop Output:", even1)
print("Comprehension Output:", even2)

# Verify output
print("Match:", even1 == even2)