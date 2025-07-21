from flask import Flask, render_template, request, redirect, url_for, flash, session

app = Flask(__name__)
app.secret_key = 'your_quiz_secret_key' # Change this to a strong, random key

# Quiz questions data
quiz_questions = [
    {
        "id": 1,
        "question": "What is the capital of France?",
        "choices": ["Berlin", "Madrid", "Paris", "Rome"],
        "answer": "Paris",
        "image": None # Add image filenames here if you have them, e.g., "eiffel_tower.jpg"
    },
    {
        "id": 2,
        "question": "Which planet is known as the 'Red Planet'?",
        "choices": ["Earth", "Mars", "Jupiter", "Venus"],
        "answer": "Mars",
        "image": None
    },
    {
        "id": 3,
        "question": "What is the largest ocean on Earth?",
        "choices": ["Atlantic Ocean", "Indian Ocean", "Arctic Ocean", "Pacific Ocean"],
        "answer": "Pacific Ocean",
        "image": None
    },
    {
        "id": 4,
        "question": "Who painted the Mona Lisa?",
        "choices": ["Vincent van Gogh", "Pablo Picasso", "Leonardo da Vinci", "Claude Monet"],
        "answer": "Leonardo da Vinci",
        "image": None
    }
]

@app.route('/quiz', methods=['GET', 'POST'])
def quiz():
    # Initialize session for current question index and score if not present
    if 'current_question_index' not in session:
        session['current_question_index'] = 0
        session['score'] = 0
    
    current_question_index = session['current_question_index']

    if current_question_index >= len(quiz_questions):
        # All questions answered, redirect to final results or restart
        final_score = session['score']
        session.pop('current_question_index', None) # Clear session for new quiz
        session.pop('score', None)
        return render_template('result.html', final_score=final_score, quiz_completed=True)


    current_question = quiz_questions[current_question_index]

    if request.method == 'POST':
        user_answer = request.form.get('answer')
        
        if user_answer is None:
            flash("Please select an answer!", "warning")
            return render_template('quiz.html', question=current_question)

        is_correct = (user_answer == current_question['answer'])

        if is_correct:
            session['score'] += 1
            flash("Correct!", "success")
        else:
            flash(f"Incorrect. The correct answer was: {current_question['answer']}", "danger")
        
        # Move to the next question
        session['current_question_index'] += 1
        
        # After processing answer, redirect back to quiz to show next question or final result
        # This redirect prevents re-submission on refresh
        return redirect(url_for('quiz'))

    return render_template('quiz.html', question=current_question, question_number=current_question_index + 1, total_questions=len(quiz_questions))

@app.route('/start_quiz')
def start_quiz():
    # Reset quiz state and redirect to the first question
    session['current_question_index'] = 0
    session['score'] = 0
    return redirect(url_for('quiz'))

@app.route('/result')
def result():
    # This route will primarily be used for the final summary after all questions are answered
    # Individual question results are shown via flash messages and immediate redirection in the quiz route
    final_score = session.get('score', 0)
    total_questions = len(quiz_questions)
    
    # If session variables are still set, it means the user might have navigated here directly
    # without finishing the quiz. We can choose to show their current score or redirect.
    if 'current_question_index' in session and session['current_question_index'] < total_questions:
        flash("Quiz not completed yet!", "info")
        return redirect(url_for('quiz'))

    # If quiz is completed (session cleared in quiz() route) or direct access
    return render_template('result.html', final_score=final_score, total_questions=total_questions, quiz_completed=True)


@app.route('/')
def home():
    return render_template('home.html') # A simple home page to start the quiz

if __name__ == '__main__':
    app.run(debug=True, port=5004)