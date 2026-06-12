def print_file_info(file_name):
    f = None
    try:
        f = open("file_name","r",encoding="utf-8")
        a = f.read()
        print(a)
    except Exception as e:
        print(e)
    finally:
        if f:
            f.close()
def append_to_file(file_name,data):
    f = open("file_name","a",encoding = "utf-8")
    f.write(data)
    f.write("\n")
    f.close()

if __name__ == '__main__':
    append_to_file("D:/tw.txt","hello")