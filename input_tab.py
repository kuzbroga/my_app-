# Загрузка библиотек
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QComboBox,
                             QLineEdit, QPushButton, QLabel, QMessageBox)
# QWidget — базовый виджет (вкладка)
# QVBoxLayout/QHBoxLayout — компоновщики
# QComboBox — выпадающий список
# QLineEdit — поле ввода
# QPushButton — кнопка;
# QLabel — метка
# QMessageBox — всплывающее окно.
from database import session, Record, CULTURES
# session — общая сессия БД; Record — модель записи; CULTURES — справочник культур.


class InputTab(QWidget):                   # вкладка 1 — ввод данных
    def __init__(self):                    # конструктор вкладки
        super().__init__()                 # инициализация родителя QWidget
        lay = QVBoxLayout(self)            # вертикальная компоновка

        # --- поля ввода ---
        self.culture = QComboBox()
        self.culture.addItems(CULTURES)   # список культур
        self.year    = QLineEdit()
        self.year.setPlaceholderText('Год')                    # год
        self.yield_  = QLineEdit()
        self.yield_.setPlaceholderText('Урожайность, ц/га')    # урожайность
        self.price   = QLineEdit()
        self.price.setPlaceholderText('Цена 1 ц, руб')         # цена
        self.cost    = QLineEdit()
        self.cost.setPlaceholderText('Себестоимость 1 ц, руб') # себестоимость
        self.result  = QLabel('Прибыль на 1 га: —')            # метка результата

        # строки «подпись + поле»
        for lbl, w in [('Культура:', self.culture), ('Год:', self.year),
                       ('Урожайность:', self.yield_), ('Цена:', self.price),
                       ('Себестоимость:', self.cost)]:
            row = QHBoxLayout()
            row.addWidget(QLabel(lbl))
            row.addWidget(w)                                 # подпись + поле в строку
            lay.addLayout(row)                               # строку — в форму

        # кнопки -
        b1 = QPushButton('Рассчитать прибыль')
        b1.clicked.connect(self.calc)  # клик → вызов функции calc
        b2 = QPushButton('Сохранить в БД')
        b2.clicked.connect(self.save)  # клик → вызов функции save
        for w in (self.result, b1, b2): lay.addWidget(w)                       # добавить в форму
        lay.addStretch()                                                       # прижать форму кверху

    def _profit(self):                     # прибыль = урожайность × (цена − себестоимость)
        try:
            return float(self.yield_.text()) * (
                float(self.price.text()) - float(self.cost.text()))
        except ValueError:                 # некорректный ввод
            return None

    def calc(self):                        # кнопка «Рассчитать»
        p = self._profit()
        if p is None:                      # не удалось посчитать
            QMessageBox.warning(self, 'Ошибка', 'Заполните числовые поля')
        else:
            self.result.setText(f'Прибыль на 1 га: {p:.2f} руб')   # вывод результата

    def save(self):                        # кнопка «Сохранить»
        p = self._profit()
        if p is None or not self.year.text().isdigit():            # валидация
            QMessageBox.warning(self, 'Ошибка', 'Заполните все поля корректно')
            return
        session.add(Record(culture=self.culture.currentText(),    # культура
                           year=int(self.year.text()),             # год
                           yield_=float(self.yield_.text()),       # урожайность
                           price=float(self.price.text()),         # цена
                           cost=float(self.cost.text()), profit=p)) # себестоимость + прибыль
        session.commit()                   # записать в БД
        QMessageBox.information(self, 'Готово', 'Запись сохранена')
        self.result.setText('Прибыль на 1 га: —')                  # сброс метки
        for e in (self.year, self.yield_, self.price, self.cost):
            e.clear()  # очистить поля

