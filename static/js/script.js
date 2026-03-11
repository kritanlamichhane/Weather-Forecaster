// script.js - Updated Frontend Logic for the new Analytical Dashboard Layout

document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('weather-form');
    const input = document.getElementById('city-input');
    const contentArea = document.getElementById('weather-content');
    const loading = document.getElementById('loading');
    const errorMsg = document.getElementById('error-message');
    const statusNote = document.getElementById('api-status');
    const jsonCode = document.getElementById('json-code');

    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        const city = input.value.trim();
        if (!city) return;

        // UI states
        loading.classList.remove('hidden');
        contentArea.classList.add('hidden');
        errorMsg.classList.add('hidden');
        statusNote.textContent = "Fetching data...";
        statusNote.style.color = "inherit";

        try {
            const response = await fetch(`/weather?city=${encodeURIComponent(city)}`);
            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || 'Failed to fetch API data.');
            }

            // === Update Main Weather Card ===
            document.getElementById('city-name').textContent = `${data.current.city}, ${data.current.country}`;
            document.getElementById('current-temp').innerHTML = `${Math.round(data.current.temp)}&deg;C`;
            document.getElementById('weather-desc').textContent = data.current.description;
            document.getElementById('weather-icon').src = `https://openweathermap.org/img/wn/${data.current.icon}@4x.png`;
            
            // Metrics
            document.getElementById('humidity').textContent = `${data.current.humidity}%`;
            document.getElementById('wind-speed').textContent = `${data.current.wind_speed} m/s`;

            // === Update ML Prediction Card ===
            // Target the new ML elements
            const mlTempDisplay = document.getElementById('ml-temp-display');
            const mlConfidenceText = document.getElementById('ml-confidence-text');
            const mlConfidenceBar = document.getElementById('ml-confidence-bar');
            const mlHumidityText = document.getElementById('ml-humidity-text');
            const mlHumidityBar = document.getElementById('ml-humidity-bar');

            // Set text values
            mlTempDisplay.innerHTML = `${Math.round(data.ml_prediction.tomorrow_temp)}&deg;<span>C</span>`;
            mlConfidenceText.textContent = `${data.ml_prediction.confidence_score}%`;
            mlHumidityText.textContent = `~${data.ml_prediction.tomorrow_humidity}%`;

            // Set progress bar widths (animate via CSS transition)
            // Small delay to allow CSS transitions to trigger after removing 'hidden' from parent
            setTimeout(() => {
                mlConfidenceBar.style.width = `${data.ml_prediction.confidence_score}%`;
                mlHumidityBar.style.width = `${data.ml_prediction.tomorrow_humidity}%`;
            }, 100);

            // === Update 5-Day Forecast ===
            const forecastContainer = document.getElementById('forecast-container');
            forecastContainer.innerHTML = ''; // clear

            if (data.forecast && data.forecast.length > 0) {
                data.forecast.forEach(day => {
                    // Extract properties
                    const dateObj = new Date(day.date + 'T12:00:00');
                    const dayStr = dateObj.toLocaleDateString('en-US', { weekday: 'short' });
                    // Provide a mock min/max range for the screenshot visual since our backend gives one temp
                    const minTemp = Math.round(day.temp - 2);
                    const maxTemp = Math.round(day.temp + 2);

                    const card = document.createElement('div');
                    card.className = 'forecast-card';
                    card.innerHTML = `
                        <div class="f-day">${dayStr}</div>
                        <img class="f-icon" src="https://openweathermap.org/img/wn/${day.icon}@2x.png" alt="icon">
                        <div class="f-temp">${maxTemp}&deg;C / ${minTemp}&deg;C</div>
                    `;
                    forecastContainer.appendChild(card);
                });
            } else {
                forecastContainer.innerHTML = '<span>No forecast available.</span>';
            }

            // === Update Sidebar Demo Details ===
            statusNote.textContent = "Functional, API Connected";
            statusNote.style.color = "green";
            
            // Generate a pretty-printed snippet of the JSON to show in the demo panel
            const snippet = {
                "main": {
                    "temp": data.current.temp,
                    "humidity": data.current.humidity
                },
                "weather": [
                    {
                        "description": data.current.description.toLowerCase()
                    }
                ],
                "ml_prediction": {
                    "tomorrow_temp": data.ml_prediction.tomorrow_temp
                }
            };
            
            // Format for the pre code block
            jsonCode.innerHTML = `&lt;code&gt;\n${JSON.stringify(snippet, null, 2)}\n&lt;/code&gt;`;

            // Reveal content
            contentArea.classList.remove('hidden');

        } catch (err) {
            console.error(err);
            errorMsg.textContent = err.message;
            errorMsg.classList.remove('hidden');
            statusNote.textContent = "API Error Encountered";
            statusNote.style.color = "red";
        } finally {
            loading.classList.add('hidden');
        }
    });

    // Clear error
    input.addEventListener('input', () => {
        if (!errorMsg.classList.contains('hidden')) {
            errorMsg.classList.add('hidden');
            statusNote.textContent = "Waiting for input...";
            statusNote.style.color = "inherit";
        }
    });

});
