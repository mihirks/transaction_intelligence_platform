# # remove_header.py
# import shutil

# in_file = "transactions_old.csv"
# out_file = "transactions_no_header.csv"

# with open(in_file, "r", buffering=1024*1024) as fin, open(out_file, "w", buffering=1024*1024) as fout:
#     next(fin)          # skip header
#     shutil.copyfileobj(fin, fout)

# print("Header removed →", out_file)

import shutil

header = "timestamp,account_id,user_id,device_id,amount,is_failed,label\n"

input_file = "transactions_sorted.csv"
temp_file = "transactions_sorted_new.csv"

with open(input_file, "r") as fin, open(temp_file, "w") as fout:
    fout.write(header)          # write header first
    shutil.copyfileobj(fin, fout)  # stream copy rest of file

# replace original file
shutil.move(temp_file, input_file)



# import os

# input_file = "transactions_sorted.csv"
# output_file = "transactions_sorted_new.csv"

# with open(input_file) as fin, open(output_file, "w") as fout:
#     lines = fin.readlines()
#     fout.writelines(lines[:-1])

# os.replace(output_file, input_file)

