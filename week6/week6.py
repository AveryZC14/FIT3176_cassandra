from cassandra.cluster import Cluster
import json
import pandas as pd

def connect_to_cassandra():
    """
    Connect to the Cassandra cluster and return the session.
    """
    cluster = Cluster(['127.0.0.1'])
    session = cluster.connect()
    return session

def show_keyspace(session):
    """
    Display the existing keyspaces in the Cassandra cluster.
    """
    rows = session.execute("SELECT keyspace_name FROM system_schema.keyspaces")
    for row in rows:
        print(row.keyspace_name)
    



def task1(session):
    """
    Create keyspace and table for storing First Nations children data.
    """
    # Create keyspace if it does not exist
    session.execute("""
    CREATE KEYSPACE IF NOT EXISTS my_keyspace 
    WITH replication = {'class': 'SimpleStrategy', 'replication_factor': 1}
    """)
    
    # Set the keyspace
    session.set_keyspace('my_keyspace')
    
    # Drop the table if it exists to ensure a fresh copy is created
    session.execute("DROP TABLE IF EXISTS out_of_home_care")
    
    # Create the table
    session.execute("""
    CREATE TABLE IF NOT EXISTS out_of_home_care (
        year int PRIMARY KEY,
        fn_in_care int,
        fn_rate float,
        non_fn_in_care int,
        non_fn_rate float,
        fn_exited_care int,
        fn_returned_to_care int,
        fn_returned_rate float
    )
    """)
    print("Task 1: Table has been created.")
    results = session.execute("DESCRIBE TABLES")
    print_results(results)

def print_results(results):
    """
    Print the results of a Cassandra query in a tabular format using pandas.
    """
    columns = results.column_names
    
    data = []
    for row in results:
        data.append([getattr(row, col) for col in columns])
    
    df = pd.DataFrame(data, columns=columns)
    print(df)


def task2(session):
    """
    Insert data from FirstNationsChildren.json file into the out_of_home_care table.
    """
    with open('FirstNationsChildren.json') as f:
        data = json.load(f)

    for record in data:
        # Build the insert statement dynamically to skip missing fields
        columns = []
        values = []
        
        for field in ['year', 'fn_in_care', 'fn_rate', 'non_fn_in_care', 'non_fn_rate', 'fn_exited_care', 'fn_returned_to_care', 'fn_returned_rate']:
            if field in record:
                columns.append(field)
                values.append(record[field])
        
        query = f"INSERT INTO out_of_home_care ({', '.join(columns)}) VALUES ({', '.join(['%s'] * len(values))})"
        
        session.execute(query, values)
    print("Task 2: Data has been inserted.")

def task3(session):
    """
    Execute a query and display the results in a tabular format with shortened column names.
    """
    query = "SELECT * FROM out_of_home_care" 
    
    rows = session.execute(query)
    print_results(rows)

def task4(session, year, new_rate):
    """
    Update the fn_rate for a specific year.
    """
    query = "UPDATE out_of_home_care SET fn_rate = " + str(new_rate) +  " WHERE year = " + str(year)
    session.execute(query)
    print(f"Task 4: Data for year {year} has been updated.")

def task5(session, year):
    """
    Delete a record for a specific year from the out_of_home_care table.
    """
    query = "DELETE FROM out_of_home_care WHERE year = " + str(year)
    session.execute(query)
    print(f"Task 5: Data for year {year} has been deleted.")

def task6(session):
    print("\ntask6\n")
    query = """
    SELECT * FROM out_of_home_care WHERE year = 2010
    """
    print_results(session.execute(query))

def task7(session):
    print("\ntask7\n")
    query = """
    SELECT * FROM out_of_home_care WHERE year IN (2010,2020)
    """
    print_results(session.execute(query))

def task8(session):
    print("\ntask8\n")
    query = """
    SELECT year, fn_rate AS Percentage_in_care FROM out_of_home_care
    """
    print_results(session.execute(query))

def task9(session):
    print("\ntask9\n")
    query = """
    SELECT * FROM out_of_home_care WHERE fn_rate > 9 ALLOW FILTERING
    """
    print_results(session.execute(query))

def task10(session):
    print("\ntask10\n")
    query = """
    SELECT * FROM out_of_home_care WHERE year >= 2015 ALLOW FILTERING 
    """
    print_results(session.execute(query))


def main():
    session = connect_to_cassandra()
    show_keyspace(session)
    print("\n\n")
    task1(session)
    task2(session)
    task3(session)
    task6(session)
    task7(session)
    task8(session)
    task9(session)
    task10(session)

if __name__ == "__main__":
    main()
