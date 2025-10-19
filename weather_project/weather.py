from flask import Flask, render_template, request, redirect, url_for
import requests
import os
import json
from werkzeug.utils import secure_filename
from PIL import Image

app = Flask(__name__)

# === CONFIG ===
app.config['UPLOAD_FOLDER'] = 'static/uploads'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Get API key from environment variable
API_KEY = "Enter the key"

"""Step 1: Create a New API Key

Log in to https://home.openweathermap.org/users/sign_up

Sign in (or create a new account).

After logging in, go to:
👉 https://home.openweathermap.org/api_keys

Click "Generate Key" and type any name (e.g., FlaskWeatherApp).

Copy the key that appears (a long string of numbers and contracts).
"""



@app.route('/', methods=['GET', 'POST'])
def index():
    weather_data = None
    error_msg = None

    if request.method == 'POST':
        city = request.form.get('city')
        if city:
            try:
                # Send request to OpenWeatherMap API
                url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"
                response = requests.get(url)
                data = response.json()

                if response.status_code == 200:
                    weather_data = {
                        "city": data["name"],
                        "temperature": data["main"]["temp"],
                        "humidity": data["main"]["humidity"],
                        "wind": data["wind"]["speed"],
                        "description": data["weather"][0]["description"].capitalize()
                    }
                else:
                    error_msg = data.get("message", "Error fetching weather data.")
            except Exception as e:
                error_msg = str(e)
        else:
            error_msg = "Please enter a city name."

    # Get uploaded images
    images = os.listdir(app.config['UPLOAD_FOLDER'])

    return render_template('weather.html', weather=weather_data, error=error_msg, images=images)


@app.route('/upload', methods=['POST'])
def upload_image():
    if 'image' not in request.files:
        return redirect(url_for('index'))

    file = request.files['image']
    if file.filename == '':
        return redirect(url_for('index'))

    if file:
        filename = secure_filename(file.filename)
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)

    return redirect(url_for('index'))


@app.route('/delete/<filename>')
def delete_image(filename):
    try:
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        if os.path.exists(file_path):
            os.remove(file_path)
    except Exception as e:
        print(f"Error deleting image: {e}")

    return redirect(url_for('index'))


if __name__ == '__main__':
    app.run(debug=True)
