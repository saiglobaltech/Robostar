import psycopg2
from urllib.parse import quote_plus

passwords_to_try = [
    'Anish@12345',
    'Anish%4012345',
    quote_plus('Anish@12345'),
]

for pwd in passwords_to_try:
    try:
        print(f"\nTrying password: {pwd}")
        conn = psycopg2.connect(
            host='localhost',
            port=5432,
            database='robostar',
            user='postgres',
            password=pwd
        )
        print(f"✓ SUCCESS! Connected with password: {pwd}")
        conn.close()
        break
    except Exception as e:
        print(f"✗ Failed: {str(e)}")

print("\n\nAlternatively, trying with localhost IP 127.0.0.1:")
for pwd in passwords_to_try:
    try:
        print(f"\nTrying password: {pwd}")
        conn = psycopg2.connect(
            host='127.0.0.1',
            port=5432,
            database='robostar',
            user='postgres',
            password=pwd
        )
        print(f"✓ SUCCESS! Connected with password: {pwd}")
        print(f"Use this in .env: postgresql://postgres:{quote_plus(pwd)}@127.0.0.1:5432/robostar")
        conn.close()
        break
    except Exception as e:
        print(f"✗ Failed: {str(e)}")
