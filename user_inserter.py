import pandas as pd
import uuid
from datetime import datetime
import random
import os

def generate_sql_from_excel(excel_file, sql_file):
    """
    Generates an SQL script to add new records from an Excel file to a database,
    avoiding duplicates, handling circular dependencies, and updating primary_user_guid.
    """

    try:
        current_directory = os.path.dirname(os.path.abspath(__file__))
        excel_file_path = os.path.join(current_directory, excel_file)
        df = pd.read_excel(excel_file_path, header=0)
        df = df.dropna(subset=['email'])
    except FileNotFoundError:
        print(f"Error: Excel file not found: {excel_file_path}")
        return
    except Exception as e:
        print(f"Error reading Excel file: {e}")
        return

    sql_statements = []
    now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    fixed_primary_user_guid = '773b65a0-ae6f-4541-b3e4-31c471a5a258'

    sql_statements.append("START TRANSACTION;")

    # First pass: Create Accounts records with the fixed primary_user_guid, and Users records
    account_data = []  # Store data for updating Accounts and creating Users_Company_Structures
    for index, row in df.iterrows():
        first_name = row['first_name']
        last_name = row['last_name']
        email = row['email']
        ext_id = row['ext_id']

        account_guid = str(uuid.uuid4())
        user_guid = str(uuid.uuid4()) # Generate a guid for the user

        account_data.append({
            'email': email,
            'account_guid': account_guid,
            'user_guid': user_guid,  # Store the user GUID
        })

        insert_accounts_sql = f"""
        INSERT INTO Accounts (active_flag, email, change_password_token, change_password_token_expiration_date,
                             local_iso, created_at, updated_at, guid, primary_user_guid, admin_permissions)
        SELECT TRUE, '{email}', NULL, NULL, 'rus', '{now}', '{now}', '{account_guid}', '{fixed_primary_user_guid}', '00'
        WHERE NOT EXISTS (SELECT 1 FROM Accounts WHERE email = '{email}');
        """
        sql_statements.append(f"-- Insert into Accounts (if not exists) for email: {email}")
        sql_statements.append(insert_accounts_sql)

        insert_users_sql = f"""
        INSERT INTO Users (email, first_name, last_name, middle_name, active_flag, phone, ext_id, is_confirmed,
                          created_at, is_hidden, updated_at, guid, company_guid, account_guid, position_guid,
                          manager_guid, role_guid, description)
        SELECT '{email}', '{first_name}', '{last_name}', NULL, 1, NULL, '{ext_id}', TRUE, '{now}', FALSE, '{now}',
               '{user_guid}', 'bda69601-5a72-4df6-85d6-620087d2512e', '{account_guid}', NULL, NULL,
               'b65e5aca-fcef-4eb9-a66c-645ca040bf63', NULL
        WHERE EXISTS (SELECT 1 FROM Accounts WHERE email = '{email}' AND guid = '{account_guid}');
        """
        sql_statements.append(f"-- Insert into Users (if Accounts inserted) for email: {email}")
        sql_statements.append(insert_users_sql)


    # Second pass: Create Users_Company_Structures and Update Accounts primary_user_guid
    for data in account_data:
        account_guid = data['account_guid']
        user_guid = data['user_guid']
        structure_guids = ['a67bde0e-f816-4667-83a6-f6291b549ba1', '1971932b-8281-4dee-85ca-8eebe3727b24']
        structure_guid = random.choice(structure_guids)
        insert_users_company_structures_sql = f"""
        INSERT INTO Users_Company_Structures (created_at, updated_at, user_guid, structure_guid, editor_guid)
        SELECT '{now}', '{now}', '{user_guid}', '{structure_guid}', '773b65a0-ae6f-4541-b3e4-31c471a5a258'
        WHERE EXISTS (SELECT 1 FROM Users WHERE guid = '{user_guid}');
        """
        sql_statements.append(f"-- Insert into Users_Company_Structures for account_guid: {account_guid}")
        sql_statements.append(insert_users_company_structures_sql)


    # Update Accounts with the correct primary_user_guid
    for data in account_data:
        account_guid = data['account_guid']
        user_guid = data['user_guid']
        update_accounts_sql = f"""
        UPDATE Accounts
        SET primary_user_guid = '{user_guid}'
        WHERE guid = '{account_guid}';
        """
        sql_statements.append(f"-- Update Accounts primary_user_guid for account_guid: {account_guid}")
        sql_statements.append(update_accounts_sql)


    sql_statements.append("COMMIT;")

    try:
        current_directory = os.path.dirname(os.path.abspath(__file__))
        sql_file_path = os.path.join(current_directory, sql_file)

        with open(sql_file_path, "w", encoding="utf-8") as f:
            for statement in sql_statements:
                f.write(statement + "\n")
        print(f"SQL script generated successfully: {sql_file_path}")
    except Exception as e:
        print(f"Error writing to SQL file: {e}")


excel_file = "data.xlsx"
sql_file = "insert_data.sql"
generate_sql_from_excel(excel_file, sql_file)