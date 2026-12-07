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

    def transfer_money(self):
        try:
            sender_no = int(input("Enter your account number: "))
            receiver_no = int(input("Enter receivers account number: "))
            amount = float(input("Enter amount: "))

            if sender_no == receiver_no:
                print("Both Sender's and Receiever's Account Should Not be Same!")
                return

            query = """ SELECT BALANCE FROM ACCOUNTS WHERE ACCOUNT_NO = %s"""
            self.crsr.execute(query,(sender_no,))
            row = self.crsr.fetchone()

            if row == None:
                print("Sender account not found")
                return
            sender_bal = row[0]

            query = """ SELECT BALANCE FROM ACCOUNTS WHERE ACCOUNT_NO =%s"""
            self.crsr.execute(query,(receiver_no,))
            row = self.crsr.fetchone()

            if row ==None:
                print("Receiver account not found")
                return
            
            if amount > sender_bal:
                print("Insuffient Balance")
                return

            query = """ UPDATE ACCOUNTS SET BALANCE = BALANCE - %s WHERE ACCOUNT_NO = %s"""
            self.crsr.execute(query,(amount,sender_no))

            query = """ UPDATE ACCOUNTS SET BALANCE = BALANCE + %s WHERE ACCOUNT_NO = %s"""
            self.crsr.execute(query,(amount,receiver_no))

            query = """INSERT INTO TRANSACTIONS (ACCOUNT_NO,TRANSACTION_TYPE, AMOUNT,DESCRIPTION) 
                        VALUES(%s,%s,%s,%s);"""
            self.crsr.execute(query,(sender_no,'Transfer',amount,f'Transfered to Account {receiver_no}'))
            
            self.db.commit()
            print(f"{amount}/- Transferred successfully to the Account {receiver_no}")

        except ValueError as e:
            print(e)
        except mysql.connector.Error as e:
            self.db.rollback()
            print(e)

    def view_all_accounts(self):
        try:
            query = """SELECT * FROM ACCOUNTS """
            self.crsr.execute(query)
            rows = self.crsr.fetchall()

            if len(rows) == 0:
                print("NO Accounts Found in the Database")
                return

            print('<------- All Account Details ------->')
            for row in rows:
                print('---------------------------------------')
                print('Account Number      :',row[0])
                print('Account Holder Name :',row[1])
                print('Phone Number        :',row[2])
                print('Address             :',row[3])
                print('Balance             :',row[4])
                print('Created At          :',row[5])
            print('-------------------------------------------')
        except mysql.connector.Error as e:
            print(e)

    
    def update_account(self):
        try:
            acc_no = int(input("Enter account number to update: "))

            query = """SELECT * FROM ACCOUNTS WHERE ACCOUNT_NO = %s"""
            self.crsr.execute(query,(acc_no,))
            row = self.crsr.fetchone()

            if row == None:
                print("Account not found")
                return

            print("1.Update Name")
            print("2.Update Phone number")
            print("3.Update address")
            print("4.Update all details")
            choice = int(input("Enter your choice: "))
            
            match choice:
                case 1:
                    new_name = input("Enter new name: ")
                    query = """ UPDATE ACCOUNTS SET NAME = %s WHERE ACCOUNT_NO =%s"""
                    self.crsr.execute(query,(new_name,acc_no))
                    print("New name Updated successfully")
                case 2:
                    phone_no = input("Enter new Phone number: ")
                    query = """ UPDATE ACCOUNTS SET PHONE = %s WHERE ACCOUNT_NO =%s"""
                    self.crsr.execute(query,(phone_no,acc_no))
                    print("New Phone number Updated successfully")
                case 3:
                    addr = input("Enter new address: ")
                    query = """ UPDATE ACCOUNTS SET ADDRESS = %s WHERE ACCOUNT_NO =%s"""
                    self.crsr.execute(query,(addr,acc_no))
                    print("New address Updated successfully")
                case 4:
                    new_name = input("Enter new name: ")
                    phone_no = input("Enter new Phone number: ")
                    addr = input("Enter new address: ")
                    query = """ UPDATE ACCOUNTS SET ADDRESS = %s and PHONE = %s AND ADDRESS=%s WHERE ACCOUNT_NO =%s"""
                    self.crsr.execute(query,(new_name,phone_no,addr,acc_no))
                    print("All details Updated successfully")
                case _:
                    print("Invalid Choice")
            self.db.commit()

        except ValueError as e:
                    print(e)
        except mysql.connector.Error as e:
            self.db.rollback()
            print(e)

    def search_account(self):
        try:
            acc_no = int(input('Enter Account Number: '))
            query = """ SELECT * FROM ACCOUNTS WHERE ACCOUNT_NO = %s; """
            self.crsr.execute(query,(acc_no,))
            row = self.crsr.fetchone()

            if row == None:
                print('Account Not Found!')
                return

            print('-------- Account Details --------')
            print('-------------------------------------')
            print('Account Holder Name:',row[1])
            print('Phone Number:       ',row[2])
            print('Address:            ',row[3])
            print('Balance:            ',row[4])
            print('Created At:         ',row[5])
            print('-------------------------------------')
        except ValueError as e:
            print(e)

    def check_balance(self):
        try:
            acc_no = int(input('Enter Account Number: '))
            query = """ SELECT NAME,BALANCE FROM ACCOUNTS WHERE ACCOUNT_NO = %s """
            self.crsr.execute(query,(acc_no,))
            row = self.crsr.fetchone()
            if row == None:
                print('Account Not Found!')
                return

            print('\n------- Account Details -------')
            print('Account Number      :',acc_no)
            print('Account Holder Name :',row[0])
            print('Available Balance   :',row[1])
            print('---------------------------------')
        except ValueError as e:
            print(e)
        except mysql.connector.Error as e:
            print(e)

    def delete_account(self):
        try:
            acc_no = int(input("Enter your account number: "))
            query = """ SELECT BALANCE FROM ACCOUNTS WHERE ACCOUNT_NO = %s"""
            self.crsr.execute(query,(acc_no,))
            row = self.crsr.fetchone()

            if row == None:
                print("Account not found !")
                return

            if row[0] != 0:
                print(f'Your account contain {row[0]} rupees. Transfer that money')
                return

            choice  = input('Confirm Delete? (yes/no): ')
            if choice.lower() == 'no':
                print('Deletion Cancelled!')
                return
            
            query = """ DELETE FROM ACCOUNTS WHERE ACCOUNT_NO =%s"""
            self.crsr.execute(query,(acc_no,))
            print(f'Account {acc_no} Deleted Successfully!')
            self.db.commit()
        except ValueError as e:
            print(e)
        except mysql.connector.Error as e:
            self.db.rollback()
            print(e)


    def transaction_history(self):
        try:
            acc_no = int(input('Enter Account Number: '))

            query = """ SELECT * FROM ACCOUNTS WHERE ACCOUNT_NO = %s """
            self.crsr.execute(query,(acc_no,))
            row = self.crsr.fetchone()

            if row == None:
                print('Account Not Found!')
                return

            query = """ SELECT * FROM TRANSACTIONS WHERE ACCOUNT_NO = %s ORDER BY TRANSACTION_ID DESC """
            self.crsr.execute(query,(acc_no,))
            rows = self.crsr.fetchall()
            print('------- Transaction History -------')
            for row in rows:
                print('-------------------------------------')
                print('Transaction ID   :',row[0])
                print('Transaction Type :',row[2])
                print('Amount           :',row[3])
                print('Description      :',row[4])
                print('Date             :',row[5])
            print('-------------------------------------')
        except ValueError as e:
            print(e)
        except mysql.connector.Error as e:
            print(e)


class BankApp:
    def __init__(self):
        self.bank = Bank()

    def start(self):
        print("--------- WELCOME TO THE BANK APP ---------")

        while True:
            print('\n1. To Create Account')
            print('2. To Deposit Amount')
            print('3. To Withdraw Amount')
            print('4. To Transfer Money')
            print('5. To View All Accounts')
            print('6. To Search Account')
            print('7. To Update Account')
            print('8. To Check Balance')
            print('9. To Delete Account')
            print('10. To See Transaction History')
            print('11. To Exit')

            choice = int(input('Enter your choice: '))
            match choice:
                case 1: self.bank.create_account()
                case 2: self.bank.deposit()
                case 3: self.bank.withdraw()
                case 4: self.bank.transfer_money()
                case 5: self.bank.view_all_accounts()
                case 6: self.bank.search_account()
                case 7: self.bank.update_account()
                case 8: self.bank.check_balance()
                case 9: self.bank.delete_account()
                case 10: self.bank.transaction_history()
                case 11: 
                    print('Thank You, Visit Again!')
                    self.bank.db.close()
                    break
                case _: print('Please enter a Valid Choice...')


bank = BankApp()
bank.start()
