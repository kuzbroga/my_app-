# QWidget — базовый класс для любого визуального элемента (наш ChartTab будет наследоваться от него)
# QVBoxLayout — вертикальный менеджер компоновки (элементы "столбиком")
# QHBoxLayout — горизонтальный менеджер компоновки (элементы "в ряд")
# QComboBox — выпадающий список (используется для выбора культуры и года)
# QPushButton — кнопка
# QLabel — текстовая метка
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QComboBox,
                             QPushButton, QLabel)
from PyQt5.QtCore import Qt
# FigureCanvasQTAgg — специальный "холст" — адаптер между matplotlib-фигурой и Qt-виджетом.
# Благодаря нему график matplotlib можно встроить в окно PyQt как обычный виджет.
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
# Figure — сама фигура matplotlib (контейнер для осей, графиков, легенд и т.д.)
from matplotlib.figure import Figure
# Из локального модуля database импортируем:
# session — объект SQLAlchemy-сессии (подключение к БД, через него делаются запросы)
# Record — ORM-модель записи (таблица с данными об урожае/посевах)
# CULTURES — список доступных сельхозкультур (например, ['Пшеница', 'Рожь', ...])
from database import session, Record, CULTURES

# Объявляем класс ChartTab — наследник QWidget
class ChartTab(QWidget):                   # вкладка 2 — фильтры и диаграмма
    def __init__(self):
        # Обязательный вызов конструктора родителя (QWidget) —
        # без этого виджет не будет инициализирован и работать не будет.
        super().__init__()
        # ---- КОРНЕВОЙ СЛОЙ ----
        lay = QVBoxLayout(self)
        # Создаём вертикальный слой и СРАЗУ привязываем его к self
        # (передаём self в конструктор — слой автоматически становится главным менеджером компоновки этого виджета).
        # Внутри него элементы будут расположены сверху вниз.

        # ---- СЛОЙ ФИЛЬТРОВ (горизонтальный) ----
        # Создаём горизонтальный слой для панели фильтров.
        # Пока он НЕ добавляется в корневой lay — это будет сделано позже(через lay.addLayout(flt))
        flt = QHBoxLayout()
        # ---- ВЫПАДАЮЩИЙ СПИСОК КУЛЬТУР ----
        # Создаём выпадающий список и сохраняем ссылку в атрибуте self,
        # чтобы к нему можно было обращаться из других методов (например, при построении графика).
        self.f_culture = QComboBox()
        # Первым пунктом добавляем строку 'Все' — это будет означать "без фильтра по культуре"
        # (показывать данные по всем культурам сразу).
        self.f_culture.addItem('Все')
        # ---- ВЫПАДАЮЩИЙ СПИСОК ГОДОВ ----
        # Одной строкой добавляем все культуры из списка CULTURES.
        # В итоге в выпадающем списке: ['Все', <культура1>, <культура2>, ...].
        self.f_culture.addItems(CULTURES)
        # ---- ВЫПАДАЮЩИЙ СПИСОК ГОДОВ ----
        # Создаём второй выпадающий список — для выбора года.
        # Сохраняем в self.f_year, чтобы потом читать выбранное значение.
        self.f_year = QComboBox()
        # Вызываем ВНУТРЕННИЙ метод, который наполняет список годов значениями из базы данных
        self._reload_years()
        # ---- КНОПКА "ПОКАЗАТЬ ДИАГРАММУ" ----
        # Создаём кнопку с подписью. Пока сохранена в локальной переменной btn, т.к.
        #  обращение будет внутри класса
        btn = QPushButton('Показать диаграмму')
        # Подключаем сигнал нажатия кнопки к методу draw (построение диаграммы)
        btn.clicked.connect(self.draw)
        # В цикле добавляем в горизонтальный слой фильтров все элементы по порядку:
        # метку "Культура:", список культур, метку "Год:", список годов и кнопку.
        for w in (QLabel('Культура:'), self.f_culture,
                  QLabel('Год:'), self.f_year, btn): flt.addWidget(w)
        # Добавляем готовую панель фильтров в корневой вертикальный слой
        lay.addLayout(flt)

        # Создаём фигуру matplotlib размером 6x4 дюйма (контейнер для графика)
        self.figure = Figure(figsize=(6, 4))
        # Оборачиваем фигуру в Qt-совместимый холст (FigureCanvas), чтобы встроить в окно
        self.canvas = FigureCanvas(self.figure)
        # Добавляем холст в корневой вертикальный слой (под панелью фильтров)
        lay.addWidget(self.canvas)

        # события мыши
        # Подключаем обработчик клика мыши по холсту (для вывода данных в заголовок окна)
        self.canvas.mpl_connect('button_press_event', self.on_click)   # клик по столбцу
        # Подключаем обработчик движения мыши (для смены курсора на "руку" при наведении на столбец)
        self.canvas.mpl_connect('motion_notify_event', self.on_move)   # курсор-«рука»

    def _reload_years(self):               # обновить список годов из БД
        # Запрашиваем все записи из БД, извлекаем уникальные годы (set), сортируем по возрастанию
        years = sorted({r.year for r in session.query(Record).all()})
        # Очищаем текущий список годов в выпадающем списке
        self.f_year.clear()
        # Сначала добавляем пункт "Все" (без фильтра по году)
        self.f_year.addItem('Все')
        # Затем добавляем каждый год как строку (QComboBox работает со строками)
        for y in years: self.f_year.addItem(str(y))

    def draw(self):                        # построить диаграмму по фильтрам
        # Обновляем список годов (на случай, если в БД появились новые данные)
        self._reload_years()
        # Начинаем строить запрос к таблице Record
        q = session.query(Record)
        # Если выбрана не "Все", добавляем фильтр по культуре
        if self.f_culture.currentText() != 'Все':
            q = q.filter(Record.culture == self.f_culture.currentText())
        # Если выбран не "Все", добавляем фильтр по году (преобразуем строку в int)
        if self.f_year.currentText() != 'Все':
            q = q.filter(Record.year == int(self.f_year.currentText()))
        # Выполняем запрос с сортировкой по году и культуре, получаем список записей
        rows = q.order_by(Record.year, Record.culture).all()

        # Очищаем фигуру от предыдущего графика
        self.figure.clear()
        # Добавляем одну ось (subplot 1x1, первый) на фигуру
        ax = self.figure.add_subplot(111)
        # Если данных нет — выводим по центру надпись "Нет данных"
        if not rows:
            ax.text(0.5, 0.5, 'Нет данных', ha='center', va='center')
        else:
            # Формируем подписи для каждого столбца: "Культура\nГод"
            labels = [f'{r.culture}\n{r.year}' for r in rows]
            # Значения прибыли для каждого столбца
            vals   = [r.profit for r in rows]
            # Рисуем столбчатую диаграмму (bar) с заданным цветом
            bars = ax.bar(range(len(vals)), vals, color='#4a90d9')
            # Устанавливаем позиции меток по оси X (по количеству столбцов)
            ax.set_xticks(range(len(labels)))
            # Устанавливаем текстовые подписи по оси X с поворотом на 45° и выравниванием
            ax.set_xticklabels(labels, rotation=45, ha='right', fontsize=8)
            # Подпись оси Y
            ax.set_ylabel('Прибыль на 1 га, руб')
            # Заголовок графика
            ax.set_title('Прибыль на 1 га')
            # Включаем сетку по оси Y с прозрачностью 0.3
            ax.grid(axis='y', alpha=0.3)
            # Сохраняем ссылки на столбцы и соответствующие им записи для обработки кликов
            self._bars, self._rows = bars, rows
        # Перерисовываем холст, чтобы отобразить изменения
        self.canvas.draw()

    def on_click(self, event):             # клик по столбцу — данные в заголовок
        # Проверяем, что клик был внутри осей и что данные для кликов сохранены
        if event.inaxes and hasattr(self, '_bars'):
            # Перебираем все столбцы и соответствующие им записи
            for bar, row in zip(self._bars, self._rows):
                # Если точка клика попала в столбец (contains возвращает (bool, dict))
                if bar.contains(event)[0]:
                    # Устанавливаем заголовок окна с информацией о культуре, годе и прибыли
                    self.setWindowTitle(
                        f'{row.culture} {row.year}: {row.profit:.2f} руб/га')
                    # Выходим из цикла после первого найденного столбца
                    break

    def on_move(self, event):              # курсор-«рука» над столбцом
        # Проверяем, что курсор внутри осей и данные для кликов существуют
        if event.inaxes and hasattr(self, '_bars'):
            # Проверяем, находится ли курсор над каким-либо столбцом
            over = any(bar.contains(event)[0] for bar in self._bars)
            # Устанавливаем курсор "рука" (PointingHandCursor) если над столбцом, иначе обычную стрелку
            self.canvas.setCursor(Qt.PointingHandCursor if over else Qt.ArrowCursor)