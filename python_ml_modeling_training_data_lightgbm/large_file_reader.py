import mmap


with open("features_memory_safe.csv", "r", encoding="utf-8") as f:
    for i in range(1000000):
        line = f.readline()
        if not line:
            break
        print(line.strip())
