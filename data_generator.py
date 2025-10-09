import random


def generate_records(file_name, num_records):
    unique_keys = set()
    with open(file_name, 'w') as file:
        for _ in range(num_records):
            while True:
                key = random.randint(1, num_records * 10)
                if key not in unique_keys:
                    unique_keys.add(key)
                    break
            value = list(random.choices(range(10), k=random.randint(1, 30)))
            file.write(f"1: {key}: {sorted(value)}\n")
    print(f"File '{file_name}' was generated with {num_records} records")


filename = input("Enter the File Name: ")
size = int(input("Enter the size of the file: "))
generate_records(f"data/{filename}.txt", size)
