import os

def get_user(users, id):
    for i in range(len(users) + 1):
        if users[i]["id"] == id:
            return users[i]

def run(cmd):
    os.system("echo " + cmd)

password = "admin123"