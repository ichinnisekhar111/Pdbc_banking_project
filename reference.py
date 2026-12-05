'''
Accounts:
--------
Account Number
Name
Phone Number
Address
Balance
Created at

Transaction:
------------
Transaction ID
Account Number
Transaction Type
Amount
Description
Created At


Function:
---------
Create Account
Deposit money
Withdraw money
Check balacne
Transfer money
Search Account
View All Account
Transaction History
Delete Account
Update Details
'''

import mysql.connector

class Database:
    def __init__(self):
        self.con = mysql.connector.connect(
            user='root',
            password='root',
            database='107r',
            host='localhost'
        )
        self.crsr = self.con.cursor()

    def commit(self):
        self.con.commit()

    def close(self):
        self.crsr.close()
        self.con.close()

    def rollback(self):
        self.con.rollback()
# db = Database()
# con = db.con
# crsr = db.crsr

# query = """
#             CREATE TABLE ACCOUNTS(
#             ACCOUNT_NO INT AUTO_INCREMENT PRIMARY KEY,
#             NAME VARCHAR(30) NOT NULL,PHONE VARCHAR(15) NOT NULL,
#             ADDRESS VARCHAR(255) NOT NULL, BALANCE DECIMAL(12,2)
#             DEFAULT 0.00, CREATED_AT DATETIME DEFAULT CURRENT_TIMESTAMP);
#         """

# crsr.execute(query)

# query = """
#             CREATE TABLE TRANSACTIONS(
#             TRANSACTION_ID INT AUTO_INCREMENT PRIMARY KEY,
#             ACCOUNT_NO INT NOT NULL,TRANSACTION_TYPE VARCHAR(30) NOT NULL,
#             AMOUNT DECIMAL(12,2) NOT NULL, DESCRIPTION VARCHAR(255) NOT NULL,
#             CREATED_AT DATETIME DEFAULT CURRENT_TIMESTAMP,
            
#             FOREIGN KEY (ACCOUNT_NO)
#             REFERENCES ACCOUNTS(ACCOUNT_NO)
#             ON DELETE CASCADE
#             ) AUTO_INCREMENT = 101;
#         """

# crsr.execute(query)
# db.commit()

class Bank:
    def __init__(self):
        self.db = Database()
        self.con = self.db.con
        self.crsr = self.db.crsr

    def create_account(self):
        try:
            name = input('Enter Your Name: ')
            phone = input('Enter Your Phone Number: ')
            addr = input('Enter Your Address: ')
            balance = float(input('Enter Your Initial Balance: '))

            query = """
                        INSERT INTO ACCOUNTS
                        (NAME,PHONE,ADDRESS,BALANCE)
                        VALUES(%s,%s,%s,%s);
                    """
            self.crsr.execute(query,(name,phone,addr,balance))

            acc_no = self.crsr.lastrowid

            query = """
                        INSERT INTO TRANSACTIONS
                        (ACCOUNT_NO,TRANSACTION_TYPE,
                        AMOUNT,DESCRIPTION)
                        VALUES(%s,%s,%s,%s);
                    """
            self.crsr.execute(query,(acc_no,'Deposit',balance,'Initail Amount'))
            print('Account Created Successfully!')
            print('Account Number: ',acc_no)
            self.db.commit()
        except ValueError as e:
            print(e)
        except mysql.connector.Error as e:
            self.db.rollback()
            print(e)

    def deposit(self):
        try:
            acc_no = int(input('Enter Your Account Number: '))
            amount = float(input('Enter Your Amount: '))

            if amount <= 0:
                print('Amount should be greater than zero!')
                return

            query = """
                        SELECT * FROM ACCOUNTS
                        WHERE ACCOUNT_NO = %s;
                    """
            self.crsr.execute(query,(acc_no,))
            row = self.crsr.fetchone()

            if row == None:
                print('Account Not Found!')
                return

            query = """
                        UPDATE ACCOUNTS
                        SET BALANCE = BALANCE + %s
                        WHERE ACCOUNT_NO = %s;
                    """
            self.crsr.execute(query,(amount,acc_no))

            query = """
                        INSERT INTO TRANSACTIONS
                        (ACCOUNT_NO,TRANSACTION_TYPE,
                        AMOUNT,DESCRIPTION)
                        VALUES(%s,%s,%s,%s);
                    """
            self.crsr.execute(query,(acc_no,'Deposit',amount,'Cash Credited'))
            print(f'{amount}/- amount Credited Successfuly!')
            self.db.commit()
        except ValueError as e:
            print(e)
        except mysql.connector.Error as e:
            self.db.rollback()
            print(e)

    def withdraw(self):
        try:
            acc_no = int(input('Enter Your Account Number: '))
            amount = float(input('Enter Your Amount: '))

            if amount <= 0:
                print('Amount should be greater than zero!')
                return

            query = """
                        SELECT BALANCE FROM ACCOUNTS
                        WHERE ACCOUNT_NO = %s;
                    """

            self.crsr.execute(query,(acc_no,))
            row = self.crsr.fetchone()

            if row == None:
                print('Account Not Found!')
                return

            balance = row[0]

            if balance < amount:
                print('Insufficient Balance!')
                return

            query = """
                        UPDATE ACCOUNTS
                        SET BALANCE = BALANCE - %s
                        WHERE ACCOUNT_NO = %s;
                    """
            self.crsr.execute(query,(amount,acc_no))

            query = """
                        INSERT INTO TRANSACTIONS
                        (ACCOUNT_NO,TRANSACTION_TYPE,
                        AMOUNT,DESCRIPTION)
                        VALUES(%s,%s,%s,%s);
                    """
            self.crsr.execute(query,(acc_no,'Withdraw',amount,'Cash Debited'))
            print(f'{amount}/- amount debited successfully!')
            self.db.commit()
        except ValueError as e:
            print(e)
        except mysql.connector.Error as e:
            self.db.rollback()
            print(e)
            

            

b = Bank()
# b.create_account()
# b.deposit()
b.withdraw()