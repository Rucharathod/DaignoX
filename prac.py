s="    Computerooo"
# print(len(s))
# print(s.capitalize())
# print(s.casefold())
# print(s.count('o'))
# print(s.split())
# print(s.strip())
mlist=[1]
# print(mlist[4:0:-1])  # Slicing the list
# mlist.append("new element: 3")
print(mlist)  # Appending to the list
# mlist.insert(0,"first element: me")
# print(mlist)  # Inserting at the beginning of the list
# tuple_o=(1,"hello",2.3,False)
tupll=(3,)
t1=(1,2,3)
t2=(4,5,6)
t3=t1+t2
print(t3)
t3=t2+t1

print(t3)
t3=t1+t2+("hell","ji")
print(t3)  # This will print 3, not a tuple
print(t3[1:3:1])
strw="hello"
t=tuple(strw)
print(t)
s=[1,2,3,4,5]
t=tuple(s)
print(t)
sq={1,2,3,4,5}
t=tuple(sq)
print(t)  # This will print the tuple created from the set
qw=range(5)
t=tuple(qw)
print(t)  # This will print the tuple created from the range object
sqr={
    "a":"qwe",
    "b":"rew"
}
t=tuple(sqr)
print(t)  # This will print the tuple created from the dictionary key