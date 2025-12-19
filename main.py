import json
import sqlalchemy
from sqlalchemy.orm import sessionmaker
from models import Publisher, Book, Shop, Stock, Sale, create_tables
import os
from dotenv import load_dotenv

load_dotenv() # Эта функция найдет .env и загрузит переменные
DSN = os.getenv('DSN')
engine = sqlalchemy.create_engine(DSN)


def load_data(file_path, engine):

    create_tables(engine)
    Session = sessionmaker(bind=engine)
    model_mapping = {
        'publisher': Publisher,
        'shop': Shop,
        'book': Book,
        'stock': Stock,
        'sale': Sale,
    }
    with Session() as session:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        for record in data:
            model_name = record.get('model')
            model_class = model_mapping.get(model_name)

            if not model_class:
                print(f"Внимание: Модель '{model_name}' не найдена в маппинге.")
                continue

            fields = record.get('fields')

            try:
                obj = model_class(id=record.get('pk'), **fields)
                session.add(obj)
            except Exception as e:
                print(f"Ошибка при подготовке записи {model_name} (ID: {record.get('pk')}): {e}")

        try:
            session.commit()
            print("Данные успешно загружены в БД.")
        except Exception as e:
            print(f"Ошибка при записи в БД: {e}")
            session.rollback()

def get_shops(publisher_input, engine):
    Session = sessionmaker(bind=engine)
    session = Session()
    query = session.query(
        Book.title,
        Shop.name,
        Sale.price,
        Sale.date_sale).select_from(Shop).\
        join(Stock).\
        join(Book).\
        join(Publisher).\
        join(Sale)

    if publisher_input.isdigit():
        query = query.filter(Publisher.id == int(publisher_input))
    else:
        query = query.filter(Publisher.name == publisher_input)
    results = query.all()

    for title, shop_name, price, date_sale in results:
        print(f"{title: <40} | {shop_name: <10} | {price: <8} | {date_sale.strftime('%Y-%m-%d')}")


if __name__ == '__main__':
    load_data('tests_data.json', engine)
    p_input = input("Введите имя или ID издателя: ")
    get_shops(p_input, engine)
