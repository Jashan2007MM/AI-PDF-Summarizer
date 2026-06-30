# 🎓 AI Study Assistant

An AI-powered study assistant built with **Python**, **Flask**, and **Google Gemini AI**. It helps students upload PDF documents, generate summaries, ask questions about the uploaded content, and create study notes using artificial intelligence.

---

## ✨ Features

- 📄 Upload PDF documents
- 🤖 AI-generated summaries
- 💬 Ask questions about uploaded PDFs
- 📝 Generate study notes
- ⚡ Fast and simple Flask web interface
- 🔒 Secure API key management using `.env`

---

## 🛠️ Technologies Used

- Python
- Flask
- Google Gemini API
- HTML5
- CSS3
- JavaScript
- SQLite
- PyPDF2 (or your PDF library)

---

## 📂 Project Structure

```
AI_Study_Assistant/
│
├── app.py
├── config.py
├── requirements.txt
├── .env
├── .gitignore
├── templates/
├── static/
├── uploads/
├── database.db
└── README.md
```

---

## 🚀 Installation

### 1. Clone the repository

```bash
git clone https://github.com/Jashan2007MM/AI-PDF-Summarizer.git
```

### 2. Navigate to the project

```bash
cd AI-PDF-Summarizer
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment

Windows

```bash
venv\Scripts\activate
```

Linux / macOS

```bash
source venv/bin/activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

---

## 🔑 Environment Variables

Create a `.env` file in the project root.

Example:

```env
API_KEY=YOUR_GEMINI_API_KEY
```

> Never upload your `.env` file to GitHub.

---

## ▶️ Running the Application

```bash
python app.py
```

Then open your browser and visit:

```
http://127.0.0.1:5000
```

---

## 📖 How to Use

1. Launch the application.
2. Upload a PDF document.
3. Wait for the AI to process the document.
4. Generate summaries.
5. Ask questions related to the uploaded PDF.
6. Create AI-generated study notes.

---

## 📸 Screenshots

You can add screenshots here.

Example:

```
screenshots/homepage.png
screenshots/upload.png
screenshots/summary.png
```

---

## 📌 Future Improvements

- Multiple PDF support
- User authentication
- Chat history
- Dark mode
- Voice input
- Flashcard generation
- Quiz generation
- PDF highlighting
- Cloud deployment

---

## 🤝 Contributing

Contributions are welcome!

1. Fork the repository
2. Create a new branch

```bash
git checkout -b feature-name
```

3. Commit your changes

```bash
git commit -m "Added new feature"
```

4. Push the branch

```bash
git push origin feature-name
```

5. Open a Pull Request

---

## 👨‍💻 Author

**Jashan Chauhan**

GitHub: https://github.com/Jashan2007MM

---

## ⭐ Support

If you found this project useful, consider giving it a ⭐ on GitHub.

It helps support the project and motivates future development.
