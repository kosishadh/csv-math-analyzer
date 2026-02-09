from graphics import *
import csv
import math
from collections import Counter

# ---------------- GLOBAL DATA ----------------
data_list = []

# ---------------- LOAD CSV ----------------
def load_csv(CSV_chosen):
    """
    Loads a CSV file into data_list
    """
    with open(CSV_chosen, 'r') as file:
        csvreader = csv.reader(file)
        header = next(csvreader)
        for row in csvreader:
            data_list.append(row)

# ---------------- INPUT VALIDATION ----------------
def airport_year():
    valid_airports = ['LHR','CDG','MAD','IST','AMS','LIS','FRA','FCO','MUC','BCN']

    while True:
        airport = input("Enter the three letter airport code: ").upper().strip()
        if len(airport) != 3:
            print("Wrong code length - please enter a three-letter city code")
            continue
        if airport not in valid_airports:
            print("Unavailable city code - please enter a valid city code")
            continue
        break

    while True:
        year = input("Enter the four digit year (2000-2025): ").strip()
        if not year.isdigit() or len(year) != 4:
            print("Wrong data type - please enter a four-digit year value")
            continue
        year_num = int(year)
        if year_num < 2000 or year_num > 2025:
            print("Out of range - please enter a value from 2000 to 2025")
            continue
        break

    return airport, year

# ---------------- PROCESS DATA ----------------
def process():
    results = {
        "total_flights": 0,
        "terminal2": 0,
        "under_600_miles": 0,
        "AF_flights": 0,
        "flights_dept_in_temp_below_15degC": 0,
        "avg_BA_departure_perhour": 0,
        "BA_percent": 0,
        "percentage_AF_flights_with_delayed_departure": 0,
        "total_no_of_hour_of_rain_in_12_hours": 0,
        "full_name_of_least_common_destination": []
    }

    terminal2_count = 0
    under_600_miles_count = 0
    AF_flights_count = 0
    flights_below_15 = 0
    BA_total = 0
    AF_total = 0
    AF_delayed = 0
    rain_hours = set()
    destination_counter = Counter()

    for flight in data_list:

        if len(flight) > 8 and flight[8].strip() == '2':
            terminal2_count += 1

        try:
            if len(flight) > 5 and float(flight[5]) < 600:
                under_600_miles_count += 1
        except ValueError:
            pass

        if len(flight) > 1 and flight[1].startswith('AF'):
            AF_flights_count += 1
            AF_total += 1
            if len(flight) > 3 and flight[2] != flight[3]:
                AF_delayed += 1

        if len(flight) > 1 and flight[1].startswith('BA'):
            BA_total += 1

        if len(flight) > 10:
            weather = flight[10].lower()
            try:
                temp = float(''.join(ch for ch in weather.split()[0] if ch in '-.0123456789'))
                if temp < 15:
                    flights_below_15 += 1
            except:
                pass

            if 'rain' in weather:
                try:
                    hour = int(flight[2].split(':')[0])
                    rain_hours.add(hour)
                except:
                    pass

        if len(flight) > 4 and flight[4].strip():
            destination_counter[flight[4].strip()] += 1

    results["total_flights"] = len(data_list)
    results["terminal2"] = terminal2_count
    results["under_600_miles"] = under_600_miles_count
    results["AF_flights"] = AF_flights_count
    results["flights_dept_in_temp_below_15degC"] = flights_below_15
    results["avg_BA_departure_perhour"] = round(BA_total / 12, 2) if BA_total > 0 else 0
    results["BA_percent"] = round((BA_total / len(data_list)) * 100, 2) if data_list else 0
    results["percentage_AF_flights_with_delayed_departure"] = round((AF_delayed / AF_total) * 100, 2) if AF_total else 0
    results["total_no_of_hour_of_rain_in_12_hours"] = len(rain_hours)

    AIRPORT_NAMES = {
        'LHR':'London Heathrow','MAD':'Madrid Barajas','CDG':'Charles de Gaulle',
        'IST':'Istanbul Airport','AMS':'Amsterdam Schiphol','LIS':'Lisbon Portela',
        'FRA':'Frankfurt am Main','FCO':'Rome Fiumicino','MUC':'Munich Airport',
        'BCN':'Barcelona International Airport'
    }

    if destination_counter:
        min_count = min(destination_counter.values())
        results["full_name_of_least_common_destination"] = [
            AIRPORT_NAMES.get(dest, dest)
            for dest, count in destination_counter.items()
            if count == min_count
        ]

    return results

# ---------------- DISPLAY RESULTS ----------------
def display_results(airport, year, results):
    airport_names = {
        'LHR':'London Heathrow','CDG':'Charles de Gaulle','MAD':'Madrid Barajas',
        'IST':'Istanbul Airport','AMS':'Amsterdam Schiphol','LIS':'Lisbon Portela',
        'FRA':'Frankfurt am Main','FCO':'Rome Fiumicino','MUC':'Munich Airport',
        'BCN':'Barcelona International Airport'
    }

    airport_name = airport_names.get(airport, 'Unknown Airport')

    print("\n" + "*"*80)
    print(f"File {airport}{year}.csv selected - Planes departing {airport_name} {year}")
    print("*"*80)
    print(f"Total flights: {results['total_flights']}")
    print(f"Terminal 2 flights: {results['terminal2']}")
    print(f"Flights under 600 miles: {results['under_600_miles']}")
    print(f"Air France flights: {results['AF_flights']}")
    print(f"Flights below 15°C: {results['flights_dept_in_temp_below_15degC']}")
    print(f"Average BA departures per hour: {results['avg_BA_departure_perhour']}")
    print(f"AF delayed departures: {results['percentage_AF_flights_with_delayed_departure']}%")
    print(f"BA percentage of flights: {results['BA_percent']}%")
    print(f"Hours with rain: {results['total_no_of_hour_of_rain_in_12_hours']}")
    print(f"Least common destinations: {', '.join(results['full_name_of_least_common_destination'])}")
    print("*"*80)

# ---------------- AIRLINE VALIDATION ----------------
def validate_airline():
    valid_airlines = ['BA','AF','AY','KL','SK','TP','TK','W6','U2','FR','A3','SN','EK','QR','IB','LH']
    while True:
        airline = input("Enter airline code for histogram: ").upper().strip()
        if airline not in valid_airlines:
            print("Invalid airline code.")
            continue
        return airline

# ---------------- HISTOGRAM ----------------
def plot_histogram(airline, airport, year):
    hours = []
    for flight in data_list:
        if len(flight) > 2 and flight[1].startswith(airline):
            try:
                hours.append(int(flight[2].split(':')[0]) % 12)
            except:
                pass

    win = GraphWin("Departure Histogram", 900, 600)
    win.setBackground("white")

    counts = [hours.count(h) for h in range(12)]
    max_count = max(counts) if counts else 1

    for i in range(12):
        bar = Rectangle(Point(150, 500 - i*30),
                        Point(150 + (counts[i]/max_count)*600, 470 - i*30))
        bar.setFill("lightblue")
        bar.draw(win)

        Text(Point(120, 485 - i*30), str(i)).draw(win)
        Text(Point(770, 485 - i*30), str(counts[i])).draw(win)

    return win

# ---------------- MAIN ----------------
def main():
    global data_list

    while True:
        data_list = []
        airport, year = airport_year()
        load_csv(airport + year + '.csv')

        results = process()
        display_results(airport, year, results)

        airline = validate_airline()
        win = plot_histogram(airline, airport, year)
        print("Click histogram window to continue")
        win.getMouse()
        win.close()

        again = input("Analyse another dataset? (Y/N): ").upper()
        if again == 'N':
            print("Goodbye!")
            break

if __name__ == "__main__":
    main()