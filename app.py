from flask import Flask, render_template, request, session
from PyPDF2 import PdfReader
import sqlite3
import os
import google.generativeai as genai
from config import API_KEY

app = Flask(__name__)
app.secret_key = "study_assistant_secret_key"

# Gemini Setup
genai.configure(api_key=API_KEY)

model = genai.GenerativeModel(
    "gemini-2.5-flash"
)

# Upload folder configuration
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER


# =========================
# PDF TEXT EXTRACTION
# =========================

def extract_text_from_pdf(pdf_path):

    reader = PdfReader(pdf_path)

    text = ""

    for page in reader.pages:

        page_text = page.extract_text()

        if page_text:
            text += page_text + "\n"

    return text


# =========================
# RAG CHUNKING
# =========================

def split_into_chunks(content):

    chunks = []

    paragraphs = content.split('\n')

    current_chunk = ""

    for paragraph in paragraphs:

        if len(current_chunk) + len(paragraph) < 500:

            current_chunk += paragraph + "\n"

        else:

            chunks.append(current_chunk)

            current_chunk = paragraph + "\n"

    if current_chunk:
        chunks.append(current_chunk)

    return chunks


# =========================
# RELEVANT SECTION
# =========================

def find_relevant_section(content, keyword):

    paragraphs = content.split('\n')

    for paragraph in paragraphs:

        if keyword.lower() in paragraph.lower():

            return paragraph

    return "No relevant section found."


# =========================
# RAG RETRIEVAL
# =========================

def retrieve_relevant_chunks(content, question):

    chunks = split_into_chunks(content)

    keywords = question.lower().split()

    relevant_chunks = []

    for chunk in chunks:

        score = 0

        for word in keywords:

            if word in chunk.lower():
                score += 1

        if score > 0:

            relevant_chunks.append(
                (
                    score,
                    chunk
                )
            )

    relevant_chunks.sort(reverse=True)

    top_chunks = relevant_chunks[:3]

    context = ""

    for score, chunk in top_chunks:

        context += chunk + "\n"

    return context


# =========================
# SUMMARY GENERATION
# =========================

def generate_summary(content):

    lines = content.split('\n')

    summary = []

    for line in lines:

        line = line.strip()

        if len(line) > 20:

            summary.append(line)

        if len(summary) >= 5:
            break

    return summary


# =========================
# MCQ GENERATION
# =========================

def generate_mcqs(content):

    prompt = f"""
Generate 10 multiple-choice questions from the following notes.

For each question provide:

Question
A)
B)
C)
D)

Correct Answer

Notes:

{content}
"""

    response = model.generate_content(prompt)

    return response.text


# =========================
# AI QUESTION ANSWERING (RAG)
# =========================

def ask_ai(question, content):

    context = retrieve_relevant_chunks(
        content,
        question
    )

    print(context)

    prompt = f"""
You are an AI study assistant.

Use ONLY the following context.

Context:

{context}

Question:

{question}

If the answer isn't present in the context, say:

"I couldn't find that in the uploaded notes."

Give clear student-friendly answers.
"""

    response = model.generate_content(prompt)

    return response.text

# =========================
# DATABASE INITIALIZATION
# =========================

def init_db():

    conn = sqlite3.connect('database.db')

    cursor = conn.cursor()

    cursor.execute(
        '''
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT,
            content TEXT
        )
        '''
    )

    conn.commit()
    conn.close()


# =========================
# HOME PAGE
# =========================

@app.route('/')
def home():
    return render_template('index.html')


# =========================
# UPLOAD PAGE
# =========================

@app.route('/upload', methods=['GET', 'POST'])
def upload():

    if request.method == 'POST':

        file = request.files['file']

        if file:

            filepath = os.path.join(
                app.config['UPLOAD_FOLDER'],
                file.filename
            )

            file.save(filepath)

            pdf_text = extract_text_from_pdf(filepath)

            conn = sqlite3.connect('database.db')

            cursor = conn.cursor()

            cursor.execute(
                '''
                INSERT INTO notes (filename, content)
                VALUES (?, ?)
                ''',
                (
                    file.filename,
                    pdf_text
                )
            )

            conn.commit()
            conn.close()

            return render_template(
                'upload.html',
                message='PDF uploaded successfully!',
                extracted_text=pdf_text
            )

    return render_template('upload.html')


# =========================
# VIEW NOTES
# =========================

@app.route('/notes')
def notes():

    conn = sqlite3.connect('database.db')

    cursor = conn.cursor()

    cursor.execute(
        '''
        SELECT *
        FROM notes
        '''
    )

    notes = cursor.fetchall()

    conn.close()

    return render_template(
        'notes.html',
        notes=notes
    )


# =========================
# ASK PAGE
# =========================

@app.route('/ask')
def ask():

    return render_template(
        'ask.html'
    )


# =========================
# AI SEARCH ROUTE (RAG)
# =========================

@app.route('/search', methods=['POST'])
def search():

    question = request.form['question']

    conn = sqlite3.connect(
        'database.db'
    )

    cursor = conn.cursor()

    cursor.execute(
        '''
        SELECT content
        FROM notes
        ORDER BY id DESC
        LIMIT 1
        '''
    )

    note = cursor.fetchone()

    conn.close()

    if note:

        answer = ask_ai(
            question,
            note[0]
        )

        return render_template(
            'ai_answer.html',
            question=question,
            answer=answer
        )

    return "No notes available."

# =========================
# SUMMARY ROUTE
# =========================

@app.route('/summary')
def summary():

    conn = sqlite3.connect('database.db')

    cursor = conn.cursor()

    cursor.execute(
        '''
        SELECT filename, content
        FROM notes
        ORDER BY id DESC
        LIMIT 1
        '''
    )

    note = cursor.fetchone()

    conn.close()

    if note:

        filename = note[0]

        content = note[1]

        summary = generate_summary(content)

        return render_template(
            'summary.html',
            filename=filename,
            summary=summary
        )

    return "No notes available."


# =========================
# MCQ ROUTE
# =========================

@app.route('/mcq')
def mcq():

    conn = sqlite3.connect('database.db')

    cursor = conn.cursor()

    cursor.execute(
        '''
        SELECT filename, content
        FROM notes
        ORDER BY id DESC
        LIMIT 1
        '''
    )

    note = cursor.fetchone()

    conn.close()

    if note:

        filename = note[0]

        content = note[1]

        mcqs = generate_mcqs(content)

        return render_template(
            'mcq.html',
            filename=filename,
            mcqs=mcqs
        )

    return "No notes available."


# =========================
# CHAT PAGE
# =========================

@app.route('/chat')
def chat():

    if 'chat_history' not in session:

        session['chat_history'] = []

    return render_template(
        'chat.html',
        chat_history=session['chat_history']
    )


# =========================
# CHAT MESSAGE ROUTE
# =========================

@app.route('/chat_message', methods=['POST'])
def chat_message():

    question = request.form['question']

    conn = sqlite3.connect(
        'database.db'
    )

    cursor = conn.cursor()

    cursor.execute(
        '''
        SELECT content
        FROM notes
        ORDER BY id DESC
        LIMIT 1
        '''
    )

    note = cursor.fetchone()

    conn.close()

    if note:

        answer = ask_ai(
            question,
            note[0]
        )

        if 'chat_history' not in session:

            session['chat_history'] = []

        session['chat_history'].append(
            {
                'question': question,
                'answer': answer
            }
        )

        session.modified = True

    return render_template(
        'chat.html',
        chat_history=session['chat_history']
    )


# =========================
# CLEAR CHAT
# =========================

@app.route('/clear_chat')
def clear_chat():

    session.pop(
        'chat_history',
        None
    )

    return render_template(
        'chat.html',
        chat_history=[]
    )


# =========================
# INITIALIZE DATABASE
# =========================

init_db()


# =========================
# MAIN
# =========================

if __name__ == '__main__':

    app.run(
        debug=True
    )