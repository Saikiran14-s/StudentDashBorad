import matplotlib.pyplot as plt

students = ["Sai Kiran", "Puri", "Ranjith", "Krishna"]
hours = [10, 8 , 12, 6]
# Create line plot
plt.plot(students, hours)

plt.title("Student Study Hours")
plt.xlabel("Students Names")
plt.ylabel("Study Hours")
# Display chart
plt.show()