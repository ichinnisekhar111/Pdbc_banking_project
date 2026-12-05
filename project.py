import mysql.connector

class Database:
    def __init__(self):
        self.con = mysql.connector.connect(
            user='root',
            password='Password@5996',
            database='pdbc_banking_project',
            host='localhost' )
        self.crsr = self.con.cursor()

    def commit(self):
        self.con.commit()
    def close(self):
        self.con.close()
        self.crsr.close()
    def rollback(self):
        self.con.rollback()


db = Database()
con = db.con
crsr = db.crsr

# query = """ CREATE TABLE ACCOUNTS(
#             ACCOUNT_NO INT AUTO_INCREMENT PRIMARY KEY,
#             NAME VARCHAR(30) NOT NULL,PHONE VARCHAR(15) NOT NULL,
#             ADDRESS VARCHAR(255) NOT NULL, BALANCE DECIMAL(12,2)
#             DEFAULT 0.00, CREATED_AT DATETIME DEFAULT CURRENT_TIMESTAMP);
#         """
# crsr.execute(query)


# query = """ 
#             CREATE TABLE TRANSACTIONS
#         (   TRANSACTION_ID INT AUTO_INCREMENT PRIMARY KEY,
#             ACCOUNT_NO INT NOT NULL,TRANSACTION_TYPE VARCHAR(30) NOT NULL,
#             AMOUNT DECIMAL(10,2) NOT NULL, DESCRIPTION VARCHAR(100) NOT NULL,
#             CREATED_AT DATETIME DEFAULT CURRENT_TIMESTAMP,

#             FOREIGN KEY (ACCOUNT_NO)
#             REFERENCES ACCOUNTS(ACCOUNT_NO)
#             ON DELETE CASCADE
#         )   AUTO_INCREMENT 101;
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
            name = input("Enter your name: ")
            phone = input("Enter your phone no: ")
            addr= input("Enter your address: ")
            balance = float(input("Enter initial balance: "))

            query = """ INSERT INTO ACCOUNTS (NAME,PHONE,ADDRESS,BALANCE) 
                        VALUES (%s,%s,%s,%s);
                    """
            self.crsr.execute(query,(name,phone,addr,balance))
            acc_no = self.crsr.lastrowid

            query_2 = """ INSERT INTO TRANSACTIONS ( ACCOUNT_NO, TRANSACTION_TYPE, AMOUNT, DESCRIPTION )
                        VALUES (%s,%s,%s,%s) ;
                      """
            self.crsr.execute(query_2,(acc_no,'Deposit',balance,'Initial Amount'))
            self.db.commit()
            print("Account created successfully ")
            print('Account Number: ',acc_no)

        except ValueError as e:
            print(e)
        except mysql.connector.Error as e:
            print(e)
            self.db.rollback()


    def deposit(self):
        try:
            acc_no = int(input("Enter your account Number: "))
            amount = float(input("Enter amount to deposit: "))

            if amount <= 0:
                print("Amount should be greater then 0")
                return

            query = """ SELECT * FROM ACCOUNTS WHERE ACCOUNT_NO =%s """
            self.crsr.execute(query,(acc_no,))
            row = self.crsr.fetchone()
            if row == None:
                print("Account not found...")
                return
            
            query = """ UPDATE ACCOUNTS SET BALANCE = BALANCE + %s 
                        WHERE ACCOUNT_NO =%s """
            self.crsr.execute(query,(amount,acc_no))


            query = ''' INSERT INTO TRANSACTIONS (ACCOUNT_NO, TRANSACTION_TYPE, AMOUNT, DESCRIPTION)
                        VALUES (%s,%s,%s,%s) '''
            self.crsr.execute(query,(acc_no,'Deposit',amount,'Cash Credited'))
            self.db.commit()
            print(f"{amount}/- Rupees added Sucessfully...")
            
        except ValueError as e:
            print(e)
        except mysql.connector.Error as e:
            print(e)
            self.db.rollback()


    def withdraw(self):
        try:
            acc_no = int(input("Enter your account Number: "))
            amount = float(input("Enter amount to withdraw: "))

            if amount <= 0:
                print("Amount should be greater then zero")
                return
            query = """ SELECT BALANCE FROM ACCOUNTS WHERE ACCOUNT_NO = %s"""
            self.crsr.execute(query,(acc_no,))
            bal = self.crsr.fetchone()
            if bal == None:
                print("Account not found")
                return

            bal = bal[0]
            if amount > bal:
                print("Insuffient Balance")
                return
            query = """ UPDATE ACCOUNTS SET BALANCE = BALANCE - %s WHERE ACCOUNT_NO = %s"""
            self.crsr.execute(query,(amount,acc_no))

            query = """ INSERT INTO TRANSACTIONS (ACCOUNT_NO,TRANSACTION_TYPE,AMOUNT,DESCRIPTION) 
                        VALUES (%s,%s,%s,%s)"""
            self.crsr.execute(query,(acc_no,"Withdraw",amount,'Cash debited'))
            self.db.commit()
            print(f"{amount}/- Rupees debited successfullly")

        except ValueError as e:
            print(e)
        except mysql.connector.Error as e:
            self.db.rollback()
            print(e)

bank = Bank()
# bank.create_account()
# bank.deposit()
bank.withdraw()
