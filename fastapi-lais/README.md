This is an application intended to detect cancer on ct-scan.

We rely on Tensorflow and Keras.

Endpoints:
    - have a valid token and train our model for x amount of epochs
    - get our charts and metrics
    - detect cancer in a provided image
    - change model

To run this project use ./.venv/scripts/activate
then fastapi run main.py "uvicorn main:app --reload"