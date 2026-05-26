import tkinter as tk
from tkinter import messagebox
import requests
import csv
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

current_weather_data = None


def format_time(timestamp):
    return datetime.fromtimestamp(timestamp).strftime('%H:%M')


def get_weather():
    global current_weather_data
    city = city_entry.get().strip()

    if not city or city == "Enter City Name":
        messagebox.showwarning("Input Error", "Please enter a city name.")
        return

    api_key = "YOUR API KEY"
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric"

    try:
        response = requests.get(url)
        data = response.json()

        if response.status_code == 200:
            city_name = data["name"]
            country = data["sys"]["country"]
            temp = data["main"]["temp"]
            feels_like = data["main"]["feels_like"]
            humidity = data["main"]["humidity"]
            pressure = data["main"]["pressure"]
            wind_speed = data["wind"]["speed"]
            desc = data["weather"][0]["description"].title()
            sunrise = format_time(data["sys"]["sunrise"])
            sunset = format_time(data["sys"]["sunset"])

            location_label.config(text=f"{city_name}, {country}")
            temp_main_label.config(text=f"{round(temp)}°C")
            desc_label.config(text=desc)

            stats_label.config(text=(
                f"Feels Like: {feels_like}°C\n"
                f"Humidity: {humidity}%\n"
                f"Wind: {wind_speed} m/s\n"
                f"Pressure: {pressure} hPa\n"
                f"Sunrise: {sunrise}\n"
                f"Sunset: {sunset}"
            ))

            current_weather_data = {
                "Date": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "City": city_name,
                "Country": country,
                "Temperature": f"{temp} °C",
                "Feels Like": f"{feels_like} °C",
                "Humidity": f"{humidity}%",
                "Pressure": f"{pressure} hPa",
                "Wind Speed": f"{wind_speed} m/s",
                "Condition": desc,
                "Sunrise": sunrise,
                "Sunset": sunset
            }

        elif response.status_code == 404:
            messagebox.showerror("Not Found", f"City '{city}' not found.")
        else:
            messagebox.showerror("Error", "Could not retrieve data.")

    except Exception:
        messagebox.showerror("Error", "Check your internet connection.")


def save_to_csv():
    if not current_weather_data:
        messagebox.showwarning("No Data", "Search for weather first!")
        return

    file_exists = False

    try:
        with open("weather_log.csv", "r"):
            file_exists = True
    except FileNotFoundError:
        pass

    with open("weather_log.csv", "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=current_weather_data.keys())

        if not file_exists:
            writer.writeheader()

        writer.writerow(current_weather_data)

    messagebox.showinfo("Saved", "Weather data saved to weather_log.csv")


def save_to_pdf():
    if not current_weather_data:
        messagebox.showwarning("No Data", "Search for weather first!")
        return

    filename = f"{current_weather_data['City']}_weather_report.pdf"

    c = canvas.Canvas(filename, pagesize=letter)

    c.setFont("Helvetica-Bold", 20)
    c.drawString(180, 750, "Weather Report")

    c.setFont("Helvetica", 12)

    y = 700

    for key, value in current_weather_data.items():
        c.drawString(80, y, f"{key}: {value}")
        y -= 30

    c.save()

    messagebox.showinfo("Saved", f"PDF saved as {filename}")


root = tk.Tk()
root.title("Weather Hub")
root.geometry("400x650")
root.configure(bg="#f0f3f5")


header = tk.Frame(root, bg="#2c3e50", height=60)
header.pack(fill="x")

tk.Label(
    header,
    text="WEATHER TRACKER",
    fg="white",
    bg="#2c3e50",
    font=("Helvetica", 14, "bold")
).pack(pady=15)



input_frame = tk.Frame(root, bg="#f0f3f5")
input_frame.pack(pady=20)

city_entry = tk.Entry(
    input_frame,
    font=("Segoe UI", 14),
    width=18,
    justify='center',
    bd=0,
    highlightthickness=1
)

city_entry.insert(0, "Enter City Name")

city_entry.bind(
    "<FocusIn>",
    lambda a: city_entry.delete('0', 'end')
    if city_entry.get() == "Enter City Name" else None
)

city_entry.pack(side="left", padx=5)

search_btn = tk.Button(
    input_frame,
    text="🔍",
    command=get_weather,
    bg="#3498db",
    fg="white",
    font=("Arial", 12, "bold"),
    bd=0,
    padx=10
)

search_btn.pack(side="left")


display_frame = tk.Frame(
    root,
    bg="white",
    bd=1,
    relief="groove",
    padx=20,
    pady=20
)

display_frame.pack(pady=10, padx=30, fill="both")

location_label = tk.Label(
    display_frame,
    font=("Segoe UI", 16, "bold"),
    bg="white",
    fg="#2c3e50"
)

location_label.pack()

temp_main_label = tk.Label(
    display_frame,
    font=("Helvetica", 48, "bold"),
    bg="white",
    fg="#e67e22"
)

temp_main_label.pack()

desc_label = tk.Label(
    display_frame,
    font=("Segoe UI", 12, "italic"),
    bg="white",
    fg="#7f8c8d"
)

desc_label.pack(pady=(0, 15))

stats_label = tk.Label(
    display_frame,
    font=("Courier", 10),
    bg="#f8f9fa",
    fg="#34495e",
    justify="left",
    padx=10,
    pady=10
)

stats_label.pack(fill="x")



button_frame = tk.Frame(root, bg="#f0f3f5")
button_frame.pack(side="bottom", fill="x", pady=15)

save_btn = tk.Button(
    button_frame,
    text="SAVE TO CSV",
    command=save_to_csv,
    bg="#2ecc71",
    fg="white",
    font=("Segoe UI", 10, "bold"),
    bd=0,
    pady=10
)

save_btn.pack(side="left", expand=True, fill="x", padx=10)

pdf_btn = tk.Button(
    button_frame,
    text="SAVE TO PDF",
    command=save_to_pdf,
    bg="#e74c3c",
    fg="white",
    font=("Segoe UI", 10, "bold"),
    bd=0,
    pady=10
)

pdf_btn.pack(side="right", expand=True, fill="x", padx=10)

root.mainloop()
