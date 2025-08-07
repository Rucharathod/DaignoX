print("==============Wellcome==============")
Travel={
    "A":4000,
    "B":3000,
    "C":2000,
    "D":1000
}
convey={
    "A":6500,
    "B":5500,
    "C":4000,
    "D":2000
}
n=int(input("enter number of employes: "))
for i in range (0,n):
    ID=int(input("Enter your ID: "))
    name=input("Enter your name: ")
    level=input("Enter your level A,B,C,D: ")
    Basic_pay=int(input("Enter Your basic pay: ₹"))
    HRA=(35/100)*Basic_pay
    DA=(76/100)*Basic_pay
    ta=Travel[level]
    ca=convey[level]
    gs=int(Basic_pay+HRA+DA+ta+ca)
    print("Gross Salary of "+name +" (ID: "+str(ID)+")"+" is ₹"+str(gs))
    i+=1
