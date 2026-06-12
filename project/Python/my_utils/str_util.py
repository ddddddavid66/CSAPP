def str_reverse(s):
    '''
     功能；将字符串倒序输出和
    :param s: 字符串
    :return: 倒序的字符串
    '''
    return s[::-1]

def substr(s,x,y):
    '''
    功能：将字符串切片
    :param s: 字符串
    :param x: 切片起始位置
    :param y: 切片结束位置
    :return: 切片后的字符串
    '''
    return s[x:y:1]

if __name__ == '__main__':
    print(str_reverse('abcdefg'))
    print(substr("david",2,4))
