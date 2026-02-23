while True:
    number=int(input("enter the number: "))
    flag=False
    if number==1:
        print(f'{number} not a prime number')
    else:
        for i in range(2,number):
            if(number%i)==0:
                flag=True
                break
    if flag:
        print(f'{number} is not a prime number')
    else:
        print(f'{number} is a prime number')
        