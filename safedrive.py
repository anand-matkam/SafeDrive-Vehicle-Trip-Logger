"""
SafeDrive - Vehicle Trip Logger
Single-file Python console application based on the supplied SafeDrive project report.

Run:
    python safedrive.py

Data is stored automatically in a "safedrive_data" folder beside this file.
No third-party packages are required.
"""

import json
import os
from datetime import datetime, date


DATA_DIR = "safedrive_data"

FILES = {
    "vehicles": os.path.join(DATA_DIR, "vehicles.json"),
    "drivers": os.path.join(DATA_DIR, "drivers.json"),
    "trips": os.path.join(DATA_DIR, "trips.json"),
    "expenses": os.path.join(DATA_DIR, "expenses.json"),
    "maintenance": os.path.join(DATA_DIR, "maintenance.json"),
}

data = {
    "vehicles": [],
    "drivers": [],
    "trips": [],
    "expenses": [],
    "maintenance": [],
}


# ------------------------- FILE HANDLING -------------------------

def load_data():
    """Load all records from JSON files. Missing files are created as empty lists."""
    os.makedirs(DATA_DIR, exist_ok=True)

    for key, filename in FILES.items():
        try:
            with open(filename, "r", encoding="utf-8") as file:
                records = json.load(file)
                data[key] = records if isinstance(records, list) else []
        except FileNotFoundError:
            data[key] = []
            save_one(key)
        except (json.JSONDecodeError, OSError):
            print("Warning: Could not read", filename, "- starting with an empty list.")
            data[key] = []


def save_one(key):
    """Save one category of records."""
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(FILES[key], "w", encoding="utf-8") as file:
        json.dump(data[key], file, indent=4, ensure_ascii=False)


def save_all():
    """Save every category."""
    for key in FILES:
        save_one(key)


# ------------------------- INPUT VALIDATION -------------------------

def get_text(prompt):
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("This field cannot be empty. Please try again.")


def get_optional_text(prompt):
    return input(prompt).strip()


def get_int(prompt, minimum=0):
    while True:
        try:
            value = int(input(prompt).strip())
            if value < minimum:
                print("Enter a number greater than or equal to", minimum)
            else:
                return value
        except ValueError:
            print("Please enter a valid whole number.")


def get_float(prompt, minimum=0):
    while True:
        try:
            value = float(input(prompt).strip())
            if value < minimum:
                print("Enter a number greater than or equal to", minimum)
            else:
                return value
        except ValueError:
            print("Please enter a valid number.")


def get_date(prompt):
    while True:
        value = input(prompt + " (YYYY-MM-DD): ").strip()
        try:
            datetime.strptime(value, "%Y-%m-%d")
            return value
        except ValueError:
            print("Invalid date. Use YYYY-MM-DD, for example 2026-12-14.")


def get_optional_date(prompt):
    while True:
        value = input(prompt + " (YYYY-MM-DD, or press Enter to skip): ").strip()
        if not value:
            return ""
        try:
            datetime.strptime(value, "%Y-%m-%d")
            return value
        except ValueError:
            print("Invalid date. Use YYYY-MM-DD.")


def confirm(prompt):
    while True:
        answer = input(prompt + " (y/n): ").strip().lower()
        if answer in ("y", "yes"):
            return True
        if answer in ("n", "no"):
            return False
        print("Please enter y or n.")


def pause():
    input("\nPress Enter to return to the menu...")


# ------------------------- COMMON UTILITIES -------------------------

def next_id(records):
    """Generate the next integer ID in a list of dictionaries."""
    if not records:
        return 1
    return max(record.get("id", 0) for record in records) + 1


def find_record(records, record_id):
    for record in records:
        if record.get("id") == record_id:
            return record
    return None


def choose_record(records, label):
    if not records:
        print("No", label.lower(), "records found. Add one first.")
        return None

    print("\nAvailable", label + ":")
    for record in records:
        if label == "vehicle":
            print(f'{record["id"]}. {record["registration"]} - '
                  f'{record["make"]} {record["model"]}')
        elif label == "driver":
            print(f'{record["id"]}. {record["name"]} - {record["phone"]}')
        else:
            print(record.get("id"), "-", record)

    record_id = get_int("Enter " + label + " ID: ", 1)
    record = find_record(records, record_id)
    if record is None:
        print(label, "ID not found.")
    return record


def print_heading(title):
    print("\n" + "=" * 58)
    print(title.center(58))
    print("=" * 58)


def print_empty_message(records, label):
    if not records:
        print("No", label, "records available.")
        return True
    return False


# ------------------------- VEHICLE MODULE -------------------------

def add_vehicle():
    print_heading("ADD VEHICLE")

    registration = get_text("Registration number: ").upper()
    if any(v["registration"].upper() == registration for v in data["vehicles"]):
        print("A vehicle with this registration number already exists.")
        return

    vehicle = {
        "id": next_id(data["vehicles"]),
        "registration": registration,
        "make": get_text("Vehicle make: "),
        "model": get_text("Vehicle model: "),
        "year": get_int("Manufacturing year: ", 1886),
        "fuel": get_text("Fuel type (Petrol/Diesel/CNG/Electric/Other): "),
        "odometer": get_float("Current odometer reading (km): "),
        "status": "Active",
    }

    data["vehicles"].append(vehicle)
    save_one("vehicles")
    print("\nVehicle saved successfully. Vehicle ID:", vehicle["id"])


def view_vehicles():
    print_heading("VEHICLE RECORDS")
    if print_empty_message(data["vehicles"], "vehicle"):
        return

    for v in data["vehicles"]:
        print(f'\nVehicle ID       : {v["id"]}')
        print(f'Registration     : {v["registration"]}')
        print(f'Make / Model     : {v["make"]} {v["model"]}')
        print(f'Year             : {v["year"]}')
        print(f'Fuel             : {v["fuel"]}')
        print(f'Odometer         : {v["odometer"]:.1f} km')
        print(f'Status           : {v["status"]}')


def search_vehicle():
    print_heading("SEARCH VEHICLE")
    if print_empty_message(data["vehicles"], "vehicle"):
        return

    query = get_text("Enter vehicle ID or registration number: ").lower()
    matches = [
        v for v in data["vehicles"]
        if str(v["id"]) == query or v["registration"].lower() == query
    ]
    if not matches:
        print("No matching vehicle found.")
        return

    for v in matches:
        print(f'\nID: {v["id"]} | {v["registration"]} | '
              f'{v["make"]} {v["model"]} | {v["fuel"]} | '
              f'Odometer: {v["odometer"]} km')


def update_vehicle():
    print_heading("UPDATE VEHICLE")
    vehicle = choose_record(data["vehicles"], "vehicle")
    if vehicle is None:
        return

    print("Press Enter to keep the existing value.")
    new_make = input(f'Make [{vehicle["make"]}]: ').strip()
    new_model = input(f'Model [{vehicle["model"]}]: ').strip()
    new_fuel = input(f'Fuel [{vehicle["fuel"]}]: ').strip()
    new_status = input(f'Status [{vehicle["status"]}] (Active/Inactive): ').strip()

    if new_make:
        vehicle["make"] = new_make
    if new_model:
        vehicle["model"] = new_model
    if new_fuel:
        vehicle["fuel"] = new_fuel
    if new_status:
        if new_status.lower() in ("active", "inactive"):
            vehicle["status"] = new_status.capitalize()
        else:
            print("Invalid status. Existing status was retained.")

    if confirm("Update odometer reading?"):
        vehicle["odometer"] = get_float("New odometer reading (km): ")

    save_one("vehicles")
    print("Vehicle updated successfully.")


def delete_vehicle():
    print_heading("DELETE VEHICLE")
    vehicle = choose_record(data["vehicles"], "vehicle")
    if vehicle is None:
        return

    vehicle_id = vehicle["id"]
    linked = any(t["vehicle_id"] == vehicle_id for t in data["trips"])
    linked = linked or any(m["vehicle_id"] == vehicle_id for m in data["maintenance"])
    linked = linked or any(e.get("vehicle_id") == vehicle_id for e in data["expenses"])

    if linked:
        print("This vehicle is linked to trip, expense, or maintenance records.")
        print("Delete or reassign those records before deleting this vehicle.")
        return

    if confirm("Are you sure you want to delete this vehicle?"):
        data["vehicles"].remove(vehicle)
        save_one("vehicles")
        print("Vehicle deleted successfully.")


def vehicle_menu():
    while True:
        print_heading("VEHICLE MANAGEMENT")
        print("1. Add vehicle")
        print("2. View all vehicles")
        print("3. Search vehicle")
        print("4. Update vehicle")
        print("5. Delete vehicle")
        print("0. Back to main menu")

        choice = input("Choose an option: ").strip()
        if choice == "1":
            add_vehicle()
        elif choice == "2":
            view_vehicles()
        elif choice == "3":
            search_vehicle()
        elif choice == "4":
            update_vehicle()
        elif choice == "5":
            delete_vehicle()
        elif choice == "0":
            break
        else:
            print("Invalid choice.")
        if choice != "0":
            pause()


# ------------------------- DRIVER MODULE -------------------------

def add_driver():
    print_heading("ADD DRIVER")
    name = get_text("Driver name: ")
    phone = get_text("Phone number: ")
    license_number = get_text("Driving licence number: ").upper()

    if any(d["license_number"].upper() == license_number for d in data["drivers"]):
        print("A driver with this licence number already exists.")
        return

    driver = {
        "id": next_id(data["drivers"]),
        "name": name,
        "phone": phone,
        "license_number": license_number,
        "license_expiry": get_date("Licence expiry date"),
        "status": "Active",
    }
    data["drivers"].append(driver)
    save_one("drivers")
    print("Driver saved successfully. Driver ID:", driver["id"])


def view_drivers():
    print_heading("DRIVER RECORDS")
    if print_empty_message(data["drivers"], "driver"):
        return

    for d in data["drivers"]:
        print(f'\nDriver ID       : {d["id"]}')
        print(f'Name            : {d["name"]}')
        print(f'Phone           : {d["phone"]}')
        print(f'Licence number  : {d["license_number"]}')
        print(f'Licence expiry  : {d["license_expiry"]}')
        print(f'Status          : {d["status"]}')


def search_driver():
    print_heading("SEARCH DRIVER")
    if print_empty_message(data["drivers"], "driver"):
        return

    query = get_text("Enter driver ID, name, or licence number: ").lower()
    matches = [
        d for d in data["drivers"]
        if str(d["id"]) == query
        or query in d["name"].lower()
        or d["license_number"].lower() == query
    ]
    if not matches:
        print("No matching driver found.")
        return

    for d in matches:
        print(f'ID: {d["id"]} | {d["name"]} | Phone: {d["phone"]} | '
              f'Licence expiry: {d["license_expiry"]}')


def update_driver():
    print_heading("UPDATE DRIVER")
    driver = choose_record(data["drivers"], "driver")
    if driver is None:
        return

    print("Press Enter to keep the existing value.")
    for field, label in (
        ("name", "Name"),
        ("phone", "Phone"),
        ("license_expiry", "Licence expiry date (YYYY-MM-DD)"),
        ("status", "Status (Active/Inactive)"),
    ):
        value = input(f'{label} [{driver[field]}]: ').strip()
        if value:
            if field == "license_expiry":
                try:
                    datetime.strptime(value, "%Y-%m-%d")
                    driver[field] = value
                except ValueError:
                    print("Invalid date. Existing date retained.")
            elif field == "status":
                if value.lower() in ("active", "inactive"):
                    driver[field] = value.capitalize()
                else:
                    print("Invalid status. Existing status retained.")
            else:
                driver[field] = value

    save_one("drivers")
    print("Driver updated successfully.")


def delete_driver():
    print_heading("DELETE DRIVER")
    driver = choose_record(data["drivers"], "driver")
    if driver is None:
        return

    if any(t["driver_id"] == driver["id"] for t in data["trips"]):
        print("This driver is linked to trip records. Deletion is not allowed.")
        return

    if confirm("Are you sure you want to delete this driver?"):
        data["drivers"].remove(driver)
        save_one("drivers")
        print("Driver deleted successfully.")


def driver_menu():
    while True:
        print_heading("DRIVER MANAGEMENT")
        print("1. Add driver")
        print("2. View all drivers")
        print("3. Search driver")
        print("4. Update driver")
        print("5. Delete driver")
        print("0. Back to main menu")

        choice = input("Choose an option: ").strip()
        if choice == "1":
            add_driver()
        elif choice == "2":
            view_drivers()
        elif choice == "3":
            search_driver()
        elif choice == "4":
            update_driver()
        elif choice == "5":
            delete_driver()
        elif choice == "0":
            break
        else:
            print("Invalid choice.")
        if choice != "0":
            pause()


# ------------------------- TRIP MODULE -------------------------

def add_trip():
    print_heading("ADD TRIP")

    vehicle = choose_record(data["vehicles"], "vehicle")
    if vehicle is None:
        return
    if vehicle["status"] != "Active":
        print("This vehicle is inactive and cannot be assigned to a new trip.")
        return

    driver = choose_record(data["drivers"], "driver")
    if driver is None:
        return
    if driver["status"] != "Active":
        print("This driver is inactive and cannot be assigned to a new trip.")
        return

    start = get_text("Starting location: ")
    destination = get_text("Destination: ")
    trip_date = get_date("Trip date")
    distance = get_float("Travelled distance (km): ")
    duration = get_int("Duration (minutes): ")
    notes = get_optional_text("Notes (optional): ")

    trip = {
        "id": next_id(data["trips"]),
        "vehicle_id": vehicle["id"],
        "driver_id": driver["id"],
        "date": trip_date,
        "start": start,
        "destination": destination,
        "distance_km": distance,
        "duration_min": duration,
        "notes": notes,
    }

    data["trips"].append(trip)
    vehicle["odometer"] += distance
    save_one("trips")
    save_one("vehicles")

    print("\nTrip saved successfully.")
    display_trip(trip)


def display_trip(trip):
    vehicle = find_record(data["vehicles"], trip["vehicle_id"])
    driver = find_record(data["drivers"], trip["driver_id"])
    print("\n---------- TRIP DETAILS ----------")
    print("Trip ID       :", trip["id"])
    print("Date          :", trip["date"])
    print("Vehicle       :", vehicle["registration"] if vehicle else "Unknown")
    print("Driver        :", driver["name"] if driver else "Unknown")
    print("Route         :", trip["start"], "->", trip["destination"])
    print("Distance      :", f'{trip["distance_km"]:.2f} km')
    print("Duration      :", trip["duration_min"], "minutes")
    print("Notes         :", trip.get("notes", ""))
    print("----------------------------------")


def view_trips():
    print_heading("TRIP HISTORY")
    if print_empty_message(data["trips"], "trip"):
        return
    for trip in sorted(data["trips"], key=lambda x: x["date"], reverse=True):
        display_trip(trip)


def search_trip():
    print_heading("SEARCH TRIP")
    if print_empty_message(data["trips"], "trip"):
        return

    trip_id = get_int("Enter trip ID: ", 1)
    trip = find_record(data["trips"], trip_id)
    if trip is None:
        print("Trip not found.")
    else:
        display_trip(trip)


def delete_trip():
    print_heading("DELETE TRIP")
    trip = choose_record(data["trips"], "trip")
    if trip is None:
        return

    if any(e.get("trip_id") == trip["id"] for e in data["expenses"]):
        print("This trip has linked expenses. Delete those expenses first.")
        return

    if confirm("Delete this trip?"):
        vehicle = find_record(data["vehicles"], trip["vehicle_id"])
        if vehicle:
            vehicle["odometer"] = max(
                0, vehicle["odometer"] - trip["distance_km"]
            )
            save_one("vehicles")
        data["trips"].remove(trip)
        save_one("trips")
        print("Trip deleted successfully.")


def trip_menu():
    while True:
        print_heading("TRIP MANAGEMENT")
        print("1. Add new trip")
        print("2. View trip history")
        print("3. Search trip by ID")
        print("4. Delete trip")
        print("0. Back to main menu")

        choice = input("Choose an option: ").strip()
        if choice == "1":
            add_trip()
        elif choice == "2":
            view_trips()
        elif choice == "3":
            search_trip()
        elif choice == "4":
            delete_trip()
        elif choice == "0":
            break
        else:
            print("Invalid choice.")
        if choice != "0":
            pause()


# ------------------------- EXPENSE MODULE -------------------------

def add_expense():
    print_heading("ADD EXPENSE")

    if not data["vehicles"]:
        print("Add a vehicle before recording an expense.")
        return

    vehicle = choose_record(data["vehicles"], "vehicle")
    if vehicle is None:
        return

    print("\nExpense categories: Fuel, Toll, Parking, Maintenance, Other")
    category = get_text("Expense category: ").capitalize()
    amount = get_float("Amount (₹): ")
    expense_date = get_date("Expense date")
    description = get_optional_text("Description (optional): ")

    trip_id = None
    if data["trips"] and confirm("Link this expense to a trip?"):
        trip = choose_record(data["trips"], "trip")
        if trip is not None:
            if trip["vehicle_id"] != vehicle["id"]:
                print("That trip belongs to a different vehicle. Expense not linked.")
            else:
                trip_id = trip["id"]

    expense = {
        "id": next_id(data["expenses"]),
        "vehicle_id": vehicle["id"],
        "trip_id": trip_id,
        "category": category,
        "amount": amount,
        "date": expense_date,
        "description": description,
    }

    data["expenses"].append(expense)
    save_one("expenses")
    print(f'Expense saved successfully. Expense ID: {expense["id"]}')
    print(f'Amount recorded: ₹{amount:.2f}')


def view_expenses():
    print_heading("EXPENSE RECORDS")
    if print_empty_message(data["expenses"], "expense"):
        return

    total = 0
    for e in sorted(data["expenses"], key=lambda x: x["date"], reverse=True):
        vehicle = find_record(data["vehicles"], e["vehicle_id"])
        registration = vehicle["registration"] if vehicle else "Unknown"
        print(f'\nExpense ID: {e["id"]} | Date: {e["date"]}')
        print("Vehicle:", registration)
        print("Category:", e["category"])
        print("Amount: ₹{:.2f}".format(e["amount"]))
        print("Description:", e.get("description", ""))
        total += e["amount"]

    print("\nTOTAL EXPENSE: ₹{:.2f}".format(total))


def delete_expense():
    print_heading("DELETE EXPENSE")
    expense = choose_record(data["expenses"], "expense")
    if expense is None:
        return

    if confirm("Delete this expense?"):
        data["expenses"].remove(expense)
        save_one("expenses")
        print("Expense deleted successfully.")


def expense_menu():
    while True:
        print_heading("EXPENSE TRACKER")
        print("1. Add expense")
        print("2. View all expenses")
        print("3. Delete expense")
        print("0. Back to main menu")

        choice = input("Choose an option: ").strip()
        if choice == "1":
            add_expense()
        elif choice == "2":
            view_expenses()
        elif choice == "3":
            delete_expense()
        elif choice == "0":
            break
        else:
            print("Invalid choice.")
        if choice != "0":
            pause()


# ------------------------- MAINTENANCE MODULE -------------------------

def maintenance_status(record, vehicle):
    """Return maintenance status using service date and optional odometer target."""
    today = date.today()
    statuses = []

    next_date = record.get("next_service_date", "")
    if next_date:
        service_date = datetime.strptime(next_date, "%Y-%m-%d").date()
        if service_date < today:
            statuses.append("Overdue")
        elif service_date == today:
            statuses.append("Due")
        else:
            statuses.append("Upcoming")

    next_odo = record.get("next_service_odometer")
    if next_odo is not None and vehicle:
        if vehicle["odometer"] > next_odo:
            statuses.append("Overdue")
        elif vehicle["odometer"] == next_odo:
            statuses.append("Due")
        else:
            statuses.append("Upcoming")

    if not statuses:
        return "Not scheduled"
    if "Overdue" in statuses:
        return "Overdue"
    if "Due" in statuses:
        return "Due"
    return "Upcoming"


def add_maintenance():
    print_heading("ADD MAINTENANCE RECORD")
    vehicle = choose_record(data["vehicles"], "vehicle")
    if vehicle is None:
        return

    record = {
        "id": next_id(data["maintenance"]),
        "vehicle_id": vehicle["id"],
        "service_type": get_text("Service type (Oil change/Repair/etc.): "),
        "service_date": get_date("Service date"),
        "odometer": get_float("Odometer reading at service (km): "),
        "cost": get_float("Service cost (₹): "),
        "next_service_date": get_optional_date("Next service date"),
        "next_service_odometer": None,
    }

    if confirm("Set a next-service odometer target?"):
        record["next_service_odometer"] = get_float(
            "Next service odometer (km): "
        )

    data["maintenance"].append(record)
    save_one("maintenance")
    print("Maintenance record saved successfully. Record ID:", record["id"])


def view_maintenance():
    print_heading("MAINTENANCE RECORDS AND ALERTS")
    if print_empty_message(data["maintenance"], "maintenance"):
        return

    for record in sorted(data["maintenance"], key=lambda x: x["service_date"],
                         reverse=True):
        vehicle = find_record(data["vehicles"], record["vehicle_id"])
        registration = vehicle["registration"] if vehicle else "Unknown"
        status = maintenance_status(record, vehicle)

        print(f'\nRecord ID       : {record["id"]}')
        print(f'Vehicle         : {registration}')
        print(f'Service         : {record["service_type"]}')
        print(f'Service date    : {record["service_date"]}')
        print(f'Odometer        : {record["odometer"]:.1f} km')
        print(f'Cost            : ₹{record["cost"]:.2f}')
        print(f'Next service    : {record.get("next_service_date") or "Not set"}')
        print(f'Next odometer   : {record.get("next_service_odometer") or "Not set"}')
        print(f'Status          : {status}')


def delete_maintenance():
    print_heading("DELETE MAINTENANCE RECORD")
    record = choose_record(data["maintenance"], "maintenance")
    if record is None:
        return

    if confirm("Delete this maintenance record?"):
        data["maintenance"].remove(record)
        save_one("maintenance")
        print("Maintenance record deleted successfully.")


def maintenance_menu():
    while True:
        print_heading("MAINTENANCE MANAGEMENT")
        print("1. Add maintenance record")
        print("2. View records and service alerts")
        print("3. Delete maintenance record")
        print("0. Back to main menu")

        choice = input("Choose an option: ").strip()
        if choice == "1":
            add_maintenance()
        elif choice == "2":
            view_maintenance()
        elif choice == "3":
            delete_maintenance()
        elif choice == "0":
            break
        else:
            print("Invalid choice.")
        if choice != "0":
            pause()


# ------------------------- REPORTS MODULE -------------------------

def calculate_cost_per_km(total_cost, distance):
    if distance <= 0:
        return 0
    return total_cost / distance


def report_overview():
    print_heading("SAFEDRIVE OVERALL SUMMARY")

    total_distance = sum(t["distance_km"] for t in data["trips"])
    total_expenses = sum(e["amount"] for e in data["expenses"])
    total_maintenance = sum(m["cost"] for m in data["maintenance"])
    total_cost = total_expenses + total_maintenance
    cost_per_km = calculate_cost_per_km(total_cost, total_distance)

    print("Total vehicles       :", len(data["vehicles"]))
    print("Total drivers        :", len(data["drivers"]))
    print("Total trips          :", len(data["trips"]))
    print("Total distance       : {:.2f} km".format(total_distance))
    print("Recorded expenses    : ₹{:.2f}".format(total_expenses))
    print("Maintenance costs    : ₹{:.2f}".format(total_maintenance))
    print("Overall recorded cost: ₹{:.2f}".format(total_cost))
    print("Cost per kilometre   : ₹{:.2f}".format(cost_per_km))


def vehicle_report():
    print_heading("VEHICLE-WISE REPORT")
    if print_empty_message(data["vehicles"], "vehicle"):
        return

    for vehicle in data["vehicles"]:
        vehicle_trips = [
            t for t in data["trips"] if t["vehicle_id"] == vehicle["id"]
        ]
        vehicle_expenses = [
            e for e in data["expenses"] if e.get("vehicle_id") == vehicle["id"]
        ]
        distance = sum(t["distance_km"] for t in vehicle_trips)
        expenses = sum(e["amount"] for e in vehicle_expenses)
        print(f'\n{vehicle["registration"]} - {vehicle["make"]} {vehicle["model"]}')
        print("Trip count       :", len(vehicle_trips))
        print("Total distance   : {:.2f} km".format(distance))
        print("Expenses         : ₹{:.2f}".format(expenses))
        print("Current odometer :", "{:.2f} km".format(vehicle["odometer"]))


def driver_report():
    print_heading("DRIVER-WISE REPORT")
    if print_empty_message(data["drivers"], "driver"):
        return

    for driver in data["drivers"]:
        driver_trips = [
            t for t in data["trips"] if t["driver_id"] == driver["id"]
        ]
        distance = sum(t["distance_km"] for t in driver_trips)
        print(f'\n{driver["name"]}')
        print("Trip count     :", len(driver_trips))
        print("Total distance : {:.2f} km".format(distance))


def expense_report():
    print_heading("EXPENSE CATEGORY SUMMARY")
    if print_empty_message(data["expenses"], "expense"):
        return

    totals = {}
    for expense in data["expenses"]:
        category = expense["category"]
        totals[category] = totals.get(category, 0) + expense["amount"]

    grand_total = 0
    for category, amount in sorted(totals.items()):
        print(f"{category:<20} ₹{amount:,.2f}")
        grand_total += amount

    print("-" * 35)
    print(f"{'TOTAL':<20} ₹{grand_total:,.2f}")


def report_menu():
    while True:
        print_heading("REPORTS AND SUMMARIES")
        print("1. Overall summary")
        print("2. Vehicle-wise report")
        print("3. Driver-wise report")
        print("4. Expense category report")
        print("5. Maintenance alerts")
        print("6. Recent trips")
        print("0. Back to main menu")

        choice = input("Choose an option: ").strip()
        if choice == "1":
            report_overview()
        elif choice == "2":
            vehicle_report()
        elif choice == "3":
            driver_report()
        elif choice == "4":
            expense_report()
        elif choice == "5":
            view_maintenance()
        elif choice == "6":
            recent = sorted(data["trips"], key=lambda x: x["date"],
                            reverse=True)[:5]
            if not recent:
                print("No trips recorded yet.")
            else:
                print_heading("FIVE MOST RECENT TRIPS")
                for trip in recent:
                    display_trip(trip)
        elif choice == "0":
            break
        else:
            print("Invalid choice.")
        if choice != "0":
            pause()


# ------------------------- MAIN APPLICATION -------------------------

def welcome_screen():
    print("\n" + "*" * 58)
    print("*" + " " * 56 + "*")
    print("*" + "WELCOME TO SAFEDRIVE".center(56) + "*")
    print("*" + "VEHICLE TRIP LOGGER".center(56) + "*")
    print("*" + " " * 56 + "*")
    print("*" + "Record | Manage | Track | Review".center(56) + "*")
    print("*" * 58)
    print("\nYour vehicle information, trips and expenses in one place.")


def main_menu():
    while True:
        print_heading("SAFEDRIVE - MAIN MENU")
        print("1. Vehicles")
        print("2. Drivers")
        print("3. Trips")
        print("4. Expenses")
        print("5. Maintenance")
        print("6. Reports")
        print("0. Exit")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            vehicle_menu()
        elif choice == "2":
            driver_menu()
        elif choice == "3":
            trip_menu()
        elif choice == "4":
            expense_menu()
        elif choice == "5":
            maintenance_menu()
        elif choice == "6":
            report_menu()
        elif choice == "0":
            if confirm("Do you want to exit SafeDrive?"):
                save_all()
                print("\nThank you for using SafeDrive!")
                print("Your records have been saved. Drive safely!")
                break
        else:
            print("Invalid choice. Please select an option from 0 to 6.")


def main():
    try:
        load_data()
        welcome_screen()
        main_menu()
    except KeyboardInterrupt:
        save_all()
        print("\n\nProgram interrupted. Your records have been saved.")
    except OSError as error:
        print("\nA file operation error occurred:", error)
        print("Check that the program folder is writable.")


if __name__ == "__main__":
    main()
