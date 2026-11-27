from django.db import connection


def call_cast_of_book(title):
    with connection.cursor() as cursor:
        cursor.callproc("cast_of_book", [title])
        if cursor.description:
            columns = [column[0] for column in cursor.description]
            return columns, cursor.fetchall()
        stored_results = getattr(cursor, "stored_results", None)
        if stored_results:
            for result in stored_results():
                columns = [column[0] for column in result.description]
                return columns, result.fetchall()
    return [], []
