import os
import json
import pandas as pd
import random
from faker import Faker
from datetime import datetime, timedelta

fake = Faker('fr_FR')
Faker.seed(2026)
random.seed(2026)

NB_CUSTOMERS = 500
NB_ORDERS = 5000

PATH_BRONZE = os.path.join("data", "bronze")
os.makedirs(PATH_BRONZE, exist_ok=True)

def generate_data():
    print("⏳ Generation des donnees de la couche Bronze...")
    
    # 1. Génération des Clients (CSV)
    cities = ["Paris", "Lille", "Lyon", "Marseille", "Nantes", "Casablanca", "Rabat"]
    customers = []
    for _ in range(NB_CUSTOMERS):
        cust_id = f"CUST_{fake.unique.random_int(min=1000, max=9999)}"
        name = fake.name().upper() if random.random() < 0.1 else fake.name()
        age = random.choice([None, fake.random_int(min=18, max=80)])
        gender = random.choice(["M", "F", "Inconnu"])
        city = random.choice(cities)
        
        customers.append({
            "id_customer": cust_id,
            "name": name,
            "age": age,
            "gender": gender,
            "city": city
        })
    
    df_customers = pd.DataFrame(customers)
    df_customers.to_csv(os.path.join(PATH_BRONZE, "customers.csv"), index=False)
    print(f"✅ Fichier cree : {PATH_BRONZE}\\customers.csv")

    # 2. Génération des Commandes (JSON Lines)
    products = {
        "PC Portable": 850.0, "Smartphone": 450.0, "Casque Audio": 80.0,
        "Chaise Gaming": 180.0, "Clavier Mecanique": 65.0, "Ecran 24''": 130.0
    }
    regions = ["Nord", "Sud", "Est", "Ouest", "Centre"]
    cust_ids = df_customers["id_customer"].tolist()
    start_date = datetime(2025, 1, 1)
    
    with open(os.path.join(PATH_BRONZE, "orders.jsonl"), "w", encoding="utf-8") as f:
        for i in range(1, NB_ORDERS + 1):
            order_id = f"ORD_{i:05d}"
            id_customer = random.choice(cust_ids)
            product = random.choice(list(products.keys()))
            base_price = products[product]
            
            price = round(base_price * random.uniform(0.85, 1.15), 2)
            quantity = random.choices([1, 2, 3, 5], weights=[80, 12, 6, 2])[0]
            region = random.choice(regions)
            
            order_date = start_date + timedelta(days=random.randint(0, 450), minutes=random.randint(0, 1440))
            if random.random() < 0.05:
                date_str = order_date.strftime("%d/%m/%Y %H:%M")
            else:
                date_str = order_date.strftime("%Y-%m-%d %H:%M:%S")
                
            order_line = {
                "id_order": order_id,
                "id_customer": id_customer,
                "date": date_str,
                "product": product,
                "quantity": quantity,
                "price": price,
                "region": region
            }
            f.write(json.dumps(order_line, ensure_ascii=False) + "\n")
            
    print(f"✅ Fichier cree : {PATH_BRONZE}\\orders.jsonl")

if __name__ == "__main__":
    generate_data()