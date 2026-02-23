
def Compute_lcm(x,y):
    if x>y:
        greater=x
    else:
        greater=y
    while(True):
        if (greater%x==0)and(greater%x==0):
            lcm=greater
            break
    greater +=1
    return lcm
a=int(input("Enter the number: "))
b=int(input('Ener the number: '))
print(f"LCM of {a} and {b} is {Compute_lcm(a,b)}")