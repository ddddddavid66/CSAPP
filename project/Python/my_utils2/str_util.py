def str_util(s):
    return s[::-1]

def substr(s,x,y):
    return s[x:y]
if __name__ == '__main__':
    print(str_util('hello')) # olleh
    print(substr('helloworld',1,5)) #ello