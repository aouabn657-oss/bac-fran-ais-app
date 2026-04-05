import database as db
try:
    units = db.get_all_units()
    for u in units:
        print(f"ID: {u['id']} | Name: {u['name']}")
except Exception as e:
    print(f"Error: {e}")
