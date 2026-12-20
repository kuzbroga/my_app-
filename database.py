# Загрузка библиотек
from sqlalchemy import create_engine, Column, Integer, String, Float
# create_engine — создаёт подключение к базе данных
# Column — описывает колонку таблицы
# Integer, String, Float — типы данных колонок: целое, строка, дробное
from sqlalchemy.orm import declarative_base, sessionmaker
# подпакет SQLAlchemy для работы в стиле ORM (Object-Relational Mapping, «объектно-реляционное отображение»),
# когда таблицы БД описываются Python-классами, строки — объектами, а запросы пишутся на Python, а не на SQL.
# declarative_base — даёт базовый класс, от которого наследуются модели (таблицы).
# sessionmaker — фабрика сессий: через неё читаем и пишем в БД
import os, sys
Base = declarative_base()                        # базовый класс моделей: от него наследуются все таблицы

class Record(Base):                              # таблица записей об урожае: каждая строка БД = один объект Record
    __tablename__ = 'records'                    # имя таблицы в базе данных
    id      = Column(Integer, primary_key=True)  # первичный ключ: уникальный автоинкрементный номер записи
    culture = Column(String)                     # культура (текст: «Пшеница», «Рожь» и т.п.)
    year    = Column(Integer)                    # год урожая (целое число)
    yield_  = Column(Float)                      # урожайность, ц/га (имя с подчёркиванием, т.к. yield — слово Python)
    price   = Column(Float)                      # цена 1 ц, руб
    cost    = Column(Float)                      # себестоимость 1 ц, руб
    profit  = Column(Float)                      # прибыль на 1 га, руб (храним, чтобы не пересчитывать каждый раз)



def db_path():
    base = os.path.dirname(sys.executable if getattr(sys, 'frozen', False)
                           else os.path.abspath(__file__))
    return os.path.join(base, 'harvest.db')

engine = create_engine(f'sqlite:///{db_path()}')
# engine  = create_engine('sqlite:///harvest.db')  # подключение к SQLite: файл harvest.db появится рядом с кодом
Base.metadata.create_all(engine)                 # создать таблицу records, если её ещё нет в файле БД
session = sessionmaker(bind=engine)()            # общая сессия для вкладок: через неё читаем/пишем записи

CULTURES = ['Пшеница', 'Рожь', 'Ячмень', 'Овёс', 'Кукуруза']  # справочник культур: общий для вкладки ввода и фильтров