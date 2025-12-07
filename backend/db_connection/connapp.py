import pyodbc
import struct
import os
from azure.identity import ClientSecretCredential
from azure.core.exceptions import ClientAuthenticationError
import pandas as pd 

# --- Configuration (Load from Environment Variables for Security) ---


# Production env 
SQL_SERVER_NAME = "merit-sql-dev.database.windows.net" #os.environ.get("SQL_SERVER_NAME", "merit-sql-dev.database.windows.net")
SQL_DATABASE_NAME = "merit-sql-db" #os.environ.get("SQL_DATABASE_NAME", "merit-sql-db")

# Test env 

#SQL_SERVER_NAME = "merit-sandbox-server.database.windows.net"
#SQL_DATABASE_NAME = "Merit-sandboxDB01"

AZURE_TENANT_ID = "a94b5c88-d5da-49ee-b64e-f7a4debd3b49" #os.environ.get("AZURE_TENANT_ID", "a94b5c88-d5da-49ee-b64e-f7a4debd3b49")
AZURE_CLIENT_ID = "239f6f06-b0a7-423b-8119-a97d1f271bd3" #os.environ.get("AZURE_CLIENT_ID", "239f6f06-b0a7-423b-8119-a97d1f271bd3")
AZURE_CLIENT_SECRET = "NQQ8Q~fD0sDWyr2iF9PQEu4Pn3~ROcCmXeXCScCm" #os.environ.get("AZURE_CLIENT_SECRET", "6f365ea0-b136-4cb2-a49b-452dd7a0ba16") # <<< Loaded from env var

# --- Constant for pyodbc to pass access token ---
SQL_COPT_SS_ACCESS_TOKEN = 1256

def get_sql_connection_with_secret():
    """
    Obtains an Azure AD access token using a client secret
    and connects to Azure SQL DB.
    """
    if not all([SQL_SERVER_NAME, SQL_DATABASE_NAME, AZURE_TENANT_ID, AZURE_CLIENT_ID, AZURE_CLIENT_SECRET]):
        raise ValueError("Missing one or more required environment variables for database connection or AAD credentials.")

    try:
        # Use ClientSecretCredential to authenticate with Azure AD using your app's secret
        credential = ClientSecretCredential(
            tenant_id=AZURE_TENANT_ID,
            client_id=AZURE_CLIENT_ID,
            client_secret=AZURE_CLIENT_SECRET
        )

        # The scope for Azure SQL Database is always this default
        scope = "https://database.windows.net/.default"

        # Get the access token
        token_response = credential.get_token(scope)
        access_token = token_response.token

        # Convert token to the format expected by pyodbc
        # pyodbc expects UTF-16-LE encoded bytes, preceded by length
        token_bytes = access_token.encode("UTF-16-LE")
        token_struct = struct.pack(f'<I{len(token_bytes)}s', len(token_bytes), token_bytes)

        connection_string = (
            f"Driver={{ODBC Driver 17 for SQL Server}};" # Ensure you have this ODBC driver installed
            f"Server=tcp:{SQL_SERVER_NAME},1433;"
            f"Database={SQL_DATABASE_NAME};"
            f"Encrypt=yes;"
            f"TrustServerCertificate=no;"
            f"Connection Timeout=30;"
        )

        # Connect using the access token
        conn = pyodbc.connect(connection_string, attrs_before={SQL_COPT_SS_ACCESS_TOKEN: token_struct})
        print("Successfully connected to Azure SQL DB using Client Secret!")
        return conn


    except ClientAuthenticationError as e:
        print(f"Authentication error with client secret: {e}")
        print("Check your AZURE_TENANT_ID, AZURE_CLIENT_ID, and AZURE_CLIENT_SECRET.")
        print("Ensure the client secret has not expired and the App Registration has correct API permissions for Azure SQL Database.")
        raise
    except pyodbc.Error as e:
        sqlstate = e.args[0]
        print(f"Database connection error: {sqlstate} - {e}")
        print("Check SQL_SERVER_NAME, SQL_DATABASE_NAME, and ODBC driver installation.")
        print("Ensure the App Registration (Service Principal) is added as a user in the SQL database and has necessary permissions.")
        raise
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        raise


def fetch_table(conn, table_name):
    """
    Fetches all data from a given table and returns it as a pandas DataFrame.

    WARNING: Table names cannot be parameterized using '?' placeholders,
    so this function validates the input to avoid SQL injection.
    """
    # Basic validation to avoid SQL injection
    if not table_name.replace('.', '').replace('_', '').isalnum():
        raise ValueError("Invalid table name format. Only alphanumerics, underscore, and dot allowed.")

    query = f"SELECT * FROM {table_name}"
    df = pd.read_sql(query, conn)
    return df







   