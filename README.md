# Weather Prediction Frontend

This package includes the HTML, CSS, and JavaScript source, six ready-to-use browser files, a build script, and two CSV examples.

## Connect it to the weather backend

1. Extract this ZIP and the 12-file backend ZIP.
2. Copy this package's entire web folder into the backend folder beside server.py.
3. Run start-server.cmd from the backend folder. Keep the server window open.
4. Open http://127.0.0.1:8000/ in Chrome or Edge, or use the port printed by the server.

The dashboard sends predictions to /api/predict. Saved history uses /api/history and requires MySQL configuration. The demo and CSV uploads work without saved history.

## Edit and rebuild

Edit the relevant HTML, CSS, or JavaScript in src and then run:

    python build_frontend.py

Copy the rebuilt web folder beside server.py again. The build uses Python's standard library.

## Try CSV upload

Upload samples/synthetic-weather.csv to try the prediction workflow. Upload samples/invalid-duplicate-date.csv to check validation.
