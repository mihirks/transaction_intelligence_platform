import mmap


with open("transactions.csv", "r", encoding="utf-8") as f:
    for i in range(4000000):
        line = f.readline()
        if not line:
            break
        print(line.strip())
