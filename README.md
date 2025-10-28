# E-Commerce Chatbot

This is an e-commerce chatbot project built with Python, Flask, and other technologies. It provides a conversational interface for customers to interact with an e-commerce platform, handling queries related to FAQs, order tracking, returns, and shipping policies.

## Features

- **Conversational AI**: Uses RAG (Retrieval-Augmented Generation) pipeline for intelligent responses.
- **Knowledge Base**: Includes FAQs, order tracking, returns, and shipping policy information.
- **Backend API**: Built with Flask for handling chatbot interactions.
- **Database Integration**: Uses SQLite for storing e-commerce data.
- **Frontend**: Simple web interface for user interaction.

## Project Structure

```
ecommerce_chatbot/
├── backend/
│   ├── __init__.py
│   ├── config.py
│   ├── db.py
│   ├── main.py
│   ├── rag_pipeline.py
│   └── utils.py
├── database/
│   └── init_db.py
├── frontend/
│   └── app.py
├── knowledge_base/
│   ├── faqs.txt
│   ├── order_tracking.txt
│   ├── returns.txt
│   └── shipping_policy.txt
├── .gitignore
├── README.md
├── requirements.txt
├── TODO.md
└── ecommerce.db
```

## Installation

1. Clone the repository:
   ```
   git clone https://github.com/Srinath22082005/e-commerce_chatbot.git
   cd e-commerce_chatbot
   ```

2. Create a virtual environment:
   ```
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

4. Initialize the database:
   ```
   python database/init_db.py
   ```

## Usage

1. Run the backend server:
   ```
   python backend/main.py
   ```

2. Run the frontend:
   ```
   python frontend/app.py
   ```

3. Open your browser and navigate to `http://localhost:5000` (or the appropriate port) to interact with the chatbot.

## API Endpoints

- `GET /`: Home page
- `POST /chat`: Send a message to the chatbot
- Other endpoints as defined in `backend/main.py`

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- Built with Flask and other Python libraries
- Uses RAG pipeline for natural language processing
- Inspired by modern e-commerce chatbot implementations
