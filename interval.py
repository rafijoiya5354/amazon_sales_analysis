while True:
    lower=int(input("enter lower numer"))
    upper=int(input("Enter upper number"))
    print(f'prime numbers {lower} and {upper} are:\n')
    for i in range(lower,upper+1):
        if i>1:
            for num in range(2,i):
                if(i%num)==0:
                    break
            else:
                print(i)