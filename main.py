import sys
import random
from PyQt5.QtWidgets import *
from PyQt5.QtCore import Qt

class Question:
    def __init__(self, question, answers, right_answer):
        self.question = question
        self.answers = answers
        self.right_answer = right_answer

class MemoryCard(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Memory Card")
        self.resize(700, 500)

        self.questions = [
            Question("Государственный язык Бразилии", ["Португальский", "Бразильский", "Испанский", "Английский"], "Португальский"),
            Question("Столица Франции", ["Париж", "Лондон", "Берлин", "Рим"], "Париж"),
            Question("Сколько планет в Солнечной системе?", ["8", "7", "9", "10"], "8"),
            Question("Самая большая планета", ["Юпитер", "Земля", "Марс", "Венера"], "Юпитер"),
            Question("Сколько будет 5 × 5?", ["25", "20", "15", "30"], "25"),
            Question("Столица России", ["Москва", "Санкт-Петербург", "Казань", "Сочи"], "Москва"),
            Question("Какой газ необходим человеку для дыхания?", ["Кислород", "Азот", "Водород", "Углекислый газ"], "Кислород"),
            Question("Сколько дней в високосном году?", ["366", "365", "364", "360"], "366")
        ]

        self.cur_question = 0
        self.total = 0
        self.correct = 0

        self.main_layout = QVBoxLayout()

        self.question_form = QWidget()
        self.question_layout = QVBoxLayout()

        self.question_label = QLabel()
        self.question_label.setAlignment(Qt.AlignCenter)
        self.question_label.setStyleSheet("font-size: 22px;")

        self.answers_group = QGroupBox("Варианты ответов")
        self.answers_layout = QVBoxLayout()

        self.buttons = []
        self.radio_group = QButtonGroup(self)

        for i in range(4):
            button = QRadioButton()
            self.buttons.append(button)
            self.radio_group.addButton(button)
            self.answers_layout.addWidget(button)

        self.answers_group.setLayout(self.answers_layout)

        self.question_layout.addWidget(self.question_label)
        self.question_layout.addWidget(self.answers_group)
        self.question_form.setLayout(self.question_layout)

        self.result_form = QWidget()
        self.result_layout = QVBoxLayout()

        self.result_label = QLabel()
        self.result_label.setAlignment(Qt.AlignCenter)
        self.result_label.setStyleSheet("font-size: 24px;")

        self.result_layout.addWidget(self.result_label)
        self.result_form.setLayout(self.result_layout)

        self.button = QPushButton("Ответить")
        self.button.setFixedHeight(45)
        self.button.clicked.connect(self.click_ok)

        self.main_layout.addWidget(self.question_form)
        self.main_layout.addWidget(self.result_form)
        self.main_layout.addWidget(self.button)

        self.setLayout(self.main_layout)

        self.result_form.hide()
        random.shuffle(self.questions)
        self.ask()

    def ask(self):
        self.radio_group.setExclusive(False)

        for button in self.buttons:
            button.setChecked(False)

        self.radio_group.setExclusive(True)

        self.current = self.questions[self.cur_question]
        self.question_label.setText(self.current.question)

        answers = self.current.answers.copy()
        random.shuffle(answers)

        for i in range(4):
            self.buttons[i].setText(answers[i])

        self.question_form.show()
        self.result_form.hide()

    def check_answer(self):
        selected = self.radio_group.checkedButton()

        if selected is None:
            return

        self.total += 1

        if selected.text() == self.current.right_answer:
            self.correct += 1
            self.show_correct("Правильно!")
        else:
            self.show_correct("Неправильно!")

    def show_correct(self, text):
        self.question_form.hide()

        rating = round(self.correct / self.total * 100)

        self.result_label.setText(
            f"{text}\n\n"
            f"Правильных ответов: {self.correct}\n"
            f"Всего ответов: {self.total}\n"
            f"Рейтинг: {rating}%"
        )

        self.result_form.show()

    def show_result(self):
        self.check_answer()
        self.button.setText("Следующий вопрос")

    def show_question(self):
        self.result_form.hide()
        self.question_form.show()
        self.button.setText("Ответить")

    def next_question(self):
        self.cur_question += 1

        if self.cur_question >= len(self.questions):
            self.cur_question = 0
            random.shuffle(self.questions)

        self.ask()

    def start_test(self):
        if self.button.text() == "Ответить":
            self.show_result()
        else:
            self.next_question()
            self.show_question()
    def click_ok(self):
        if self.button.text() == "Ответить":
            if self.radio_group.checkedButton() is None:
                QMessageBox.information(self, "Memory Card", "Выбери ответ!")
                return

            self.show_result()
        else:
            self.next_question()
            self.show_question()

app = QApplication(sys.argv)
window = MemoryCard()
window.show()
sys.exit(app.exec_())