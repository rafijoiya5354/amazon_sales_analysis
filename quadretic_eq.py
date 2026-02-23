import math
a=int(input('enter coefficient of a: '))
b=int(input('enter coefficient of b: '))
c=int(input('enter coefficient of c: '))
dic=b**2-4*a*c
if dic > 0:
    root1=(-b+math.sqrt(dic))/(2*a)
    root2=(-b-math.sqrt(dic))/(2*a)
    print(f'root1: {root1}')
    print(f"root2: {root2}")
elif dic==0:
    root=-b/2*a
    print(f'root is: {root}')
else:
    real=-b/2*a
    img=math.sqrt(abs(dic))/(2*a)
    print(f'{real}+{img}i')
    print(f'{real}-{img}i')