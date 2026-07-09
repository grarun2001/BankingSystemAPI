from fastapi import FastAPI
import sqlite3
import logging

app = FastAPI()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    filename="bank.log",
    filemode="a"
)
logger = logging.getLogger(__name__)

database_connection = sqlite3.connect(
    "bank.db",
    check_same_thread=False
)
cursor = database_connection.cursor()

# Create Users Table

cursor.execute("""
CREATE TABLE IF NOT EXISTS users(
    username TEXT PRIMARY KEY,
    password TEXT,
    balance REAL)
""")
database_connection.commit()

logger.info("Database connected and users table created successfully.")

#Home endpoint

@app.get("/")
def home():
    logger.info("Home endpoint accessed.")
    return {
        "message": "Welcome to Banking System API"
    }

# Add New User

@app.post("/users")
def add_user(username: str, password: str, balance: float):
    try:
        cursor.execute(
            "INSERT INTO users VALUES(?,?,?)",
            (username, password, balance)
        )
        database_connection.commit()
        
        logger.info(f"User '{username}' added successfully.")

        return {
            "message": "User Added Successfully"
        }
    except sqlite3.IntegrityError:
        
        logger.exception(f"Failed to add user '{username}'. Username already exists.")
        
        return {
            "message": "Username Already Exists"
        }
    except Exception as e:

        logger.exception(f"Unexpected error while adding user '{username}': {e}")

        return {
            "message": "Something Went Wrong"
        }

# Check Balance

@app.get("/balance/{username}")
def check_balance(username: str, password: str):
    try:
        cursor.execute(
            "SELECT balance FROM users WHERE username=? AND password=?",
            (username, password)
        )
        result = cursor.fetchone()
        if result:

            logger.info(f"Balance checked for user '{username}'.")

            return {
                "username": username,
                "balance": result[0]
            }

        logger.warning(f"Invalid login attempt for user '{username}'.")

        return {
            "message": "Invalid Username or Password"
        }
    except Exception as e:

        logger.exception(f"Error while checking balance: {e}")

        return {
            "message": "Something Went Wrong"
        }

# Credit Account

@app.put("/credit")
def credit_account(username: str, amount: float):
    try:
        cursor.execute(
            "SELECT balance FROM users WHERE username=?",
            (username,)
        )
        result = cursor.fetchone()
        if result:
            new_balance = result[0] + amount
            cursor.execute(
                "UPDATE users SET balance=? WHERE username=?",
                (new_balance, username)
            )
            database_connection.commit()

            logger.info(
                f"Credited {amount} to '{username}'. Updated Balance = {new_balance}"
            )

            return {
                "message": "Amount Credited Successfully",
                "updated_balance": new_balance
            }

        logger.error(f"Credit failed. User '{username}' not found.")

        return {
            "message": "User Not Found"
        }

    except Exception as e:

        logger.exception(f"Error while crediting account: {e}")

        return {
            "message": "Something Went Wrong"
        }

# Debit Account

@app.put("/debit")
def debit_account(username: str, amount: float):
    try:
        cursor.execute(
            "SELECT balance FROM users WHERE username=?",
            (username,)
        )
        result = cursor.fetchone()
        if result:
            current_balance = result[0]
            if amount > current_balance:
                
                logger.warning(
                    f"Debit failed for '{username}'. Insufficient Balance."
                )

                return {
                    "message": "Insufficient Balance"
                }

            new_balance = current_balance - amount

            cursor.execute(
                "UPDATE users SET balance=? WHERE username=?",
                (new_balance, username)
            )
            database_connection.commit()

            logger.info(
                f"Debited {amount} from '{username}'. Updated Balance = {new_balance}"
            )

            return {
                "message": "Amount Debited Successfully",
                "updated_balance": new_balance
            }

        logger.error(f"Debit failed. User '{username}' not found.")

        return {
            "message": "User Not Found"
        }

    except Exception as e:

        logger.exception(f"Error while debiting account: {e}")

        return {
            "message": "Something Went Wrong"
        }

# Delete User

@app.delete("/delete/{username}")
def delete_user(username: str):
    try:
        # Check whether the user exists
        cursor.execute(
            "SELECT * FROM users WHERE username=?",
            (username,)
        )
        result = cursor.fetchone()
        if result:
            cursor.execute(
                "DELETE FROM users WHERE username=?",
                (username,)
            )
            database_connection.commit()

            logger.info(f"User '{username}' deleted successfully.")

            return {
                "message": "User Deleted Successfully"
            }

        logger.error(f"Delete failed. User '{username}' not found.")

        return {
            "message": "User Not Found"
        }

    except Exception as e:

        logger.exception(f"Error while deleting user '{username}': {e}")

        return {
            "message": "Something Went Wrong"
        }