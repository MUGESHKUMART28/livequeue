# LiveQueue

Live QR ordering for tea stalls and small canteens.

**Try it:** https://livequeue-eb7smbfrnupeuqrqmlgvj6.streamlit.app/

## The problem
At rush hour, customers crowd the counter and orders get missed.

## Features
- Customers order from their phone
- The shop sees new orders within a few seconds
- Customers see when their order is ready
- Password-protected shop page with today's sales and best seller

## Built with
Python, Streamlit, SQLite

## Run it on your computer
1. `pip install -r requirements.txt`
2. Create `.streamlit/secrets.toml` containing `password = "your-password"`
3. `streamlit run app.py`

## Limitations
- On free hosting, orders can be erased when the app restarts
- No online payment yet
