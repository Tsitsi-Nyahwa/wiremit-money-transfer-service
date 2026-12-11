\# Wiremit Money Transfer Service



A simple REST API for managing USD transfers to customers' saved recipients.



\## Project Overview



This project implements a money transfer service where customers can send USD to recipients saved under their accounts.



The service calculates a transfer fee of 3% of the transfer amount, with a minimum fee of USD 2. The customer pays the transfer amount plus the applicable fee.



\## Business Rules



\- Transfer amounts must be between USD 10 and USD 1,000.

\- The transfer fee is 3% of the amount, with a minimum of USD 2.

\- Each recipient must belong to the customer initiating the transfer.

\- New transfers are saved with a PENDING status.

\- Supported statuses are PENDING, PAID, FAILED and CANCELLED.

\- Only PENDING transfers can be cancelled.



\## Technologies



\- Python

\- FastAPI

\- SQLite

\- SQL

\- Pytest



\## Running the Project



1\. Clone the repository.

2\. Create and activate a Python virtual environment.

3\. Install the dependencies:



&#x20;  `pip install -r requirements.txt`



4\. Start the API:



&#x20;  `python -m uvicorn app.main:app --reload`



5\. Open the API documentation:



&#x20;  `http://127.0.0.1:8000/docs`



\## Testing



Run the tests using:



`python -m pytest`



\## Project Structure



\- `app/` – API application code

\- `tests/` – Automated tests

\- `schema.sql` – Database table definitions

\- `queries.sql` – Required SQL queries

\- `README.md` – Project documentation



\## Future Improvements



\- Integrate a real payment gateway.

\- Add authentication and authorization.

\- Improve transaction monitoring and logging.

\- Add support for notifications and transfer receipts.



