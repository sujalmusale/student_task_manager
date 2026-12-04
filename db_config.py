import mysql.connector

# Database connection details

def get_database_connection():
    connection = mysql.connector.connect(
        host = "gateway01.ap-southeast-1.prod.aws.tidbcloud.com",
        user = "4LCWzfK1Tg9oBaE.root",
        password = "DJSouR4grPettoHj",
        database = "student_task_manager",
        port = 4000
    )
    return connection