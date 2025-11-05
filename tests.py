#from functions.get_files_info import get_files_info
#from functions.get_file_content import get_file_content
#from functions.write_file import write_file
from functions.run_python_file import run_python_file

print(run_python_file("calculator", "main.py"))
print(run_python_file("calculator", "main.py", ["3 + 5"]))
print(run_python_file("calculator", "tests.py"))
print(run_python_file("calculator", "../main.py"))
print(run_python_file("calculator", "nonexistent.py"))
print(run_python_file("calculator", "lorem.txt"))


#Old test series 3 below

#print(write_file("calculator", "lorem.txt", "wait, this isn't lorem ipsum"))
#print(write_file("calculator", "pkg/morelorem.txt", "lorem ipsum dolor sit amet"))
#print(write_file("calculator", "/tmp/temp.txt", "this should not be allowed"))


#old test series 2 below

#print(get_file_content("calculator", "main.py"))
#print(get_file_content("calculator", "pkg/calculator.py"))
#print(get_file_content("calculator", "/bin/cat"))
#print(get_file_content("calculator", "pkg/does_not_exist.py"))

#Old test series 1 below

#result = get_files_info("calculator", ".")
#print("Result for current directory:")
#print(result)

#result = get_files_info("calculator", "pkg")
#print("Result for 'pkg' directory:")
#print(result)

#result = get_files_info("calculator", "/bin")
#print("Result for '/bin' directory:")
#print(result)

#result = get_files_info("calculator", "../")
#print("Result for '../' directory:")
#print(result) 