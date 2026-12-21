"""Generate messy sample datasets (only needed if you were not given the real CSVs)."""
import random, os
import pandas as pd
from datetime import date, timedelta
random.seed(42)
OUT = os.path.join(os.path.dirname(__file__), "..", "data", "raw")
os.makedirs(OUT, exist_ok=True)

cities = [("Chennai","Tamil Nadu"),("Mumbai","Maharashtra"),("Bengaluru","Karnataka"),("Hyderabad","Telangana"),("Delhi","Delhi")]
first = ["Arun","Priya","Karthik","Divya","Rahul","Sneha","Vikram","Anita","Suresh","Meena","Rohit","Kavya","Manoj","Lakshmi","Naveen","Pooja","Ajay","Swathi","Deepak","Nisha"]
last = ["Kumar","Sharma","Iyer","Reddy","Patel","Nair","Singh","Das","Rao","Menon"]

# ---- customers (200 unique + messy)
cust = []
for i in range(1, 201):
    city, state = random.choice(cities)
    name = f"{random.choice(first)} {random.choice(last)}"
    cust.append([f"C{i:04d}", name, f"{name.lower().replace(' ','.')}{i}@mail.com", city, state,
                 (date(2022,1,1)+timedelta(days=random.randint(0,900))).isoformat()])
c = pd.DataFrame(cust, columns=["customer_id","customer_name","Email","City","State","registration_date"])
# messiness
for idx in random.sample(range(200), 15):   # duplicate ids with different email / later reg date
    r = c.iloc[idx].copy(); r["Email"] = "alt." + r["Email"]; r["registration_date"] = "2023-12-01"; c.loc[len(c)] = r
for idx in random.sample(range(200), 10): c.loc[idx,"Email"] = random.choice(["bad.email","no@domain","@mail.com","user@@mail.com",None])
for idx in random.sample(range(200), 8): c.loc[idx,"City"] = random.choice(["chennai ","MUMBAI","bangalore","Bombay","hyderabad","New Delhi"])
for idx in random.sample(range(200), 6): c.loc[idx,"State"] = random.choice(["TN","tamil nadu","MH","KA","karnataka"])
for idx in random.sample(range(200), 5): c.loc[idx,"customer_name"] = None
for idx in random.sample(range(200), 4): c.loc[idx,"City"] = None
c.to_csv(f"{OUT}/customers.csv", index=False)

# ---- products (40)
cats = {"Electronics":(2000,40000),"Groceries":(20,500),"Clothing":(300,4000),"Home & Kitchen":(150,6000),"Sports":(200,8000)}
prods = []
n = 1
for cat,(lo,hi) in cats.items():
    for k in range(8):
        prods.append([f"P{n:03d}", f"{cat.split()[0]} Item {k+1}", cat, round(random.uniform(lo,hi),2), f"Supplier {random.randint(1,6)}"]); n+=1
p = pd.DataFrame(prods, columns=["product_id","product_name","category","unit_price","supplier_name"])
p.loc[len(p)] = p.iloc[3]            # exact duplicate
for idx in random.sample(range(40), 3): p.loc[idx,"supplier_name"] = None
for idx in random.sample(range(40), 2): p.loc[idx,"category"] = None
p.loc[5,"category"] = " electronics"
p.to_csv(f"{OUT}/products.csv", index=False)

# ---- stores (5)
stores = [["S01","Chennai Central","Chennai","Tamil Nadu","Ravi M"],["S02","Mumbai Mall","Mumbai","Maharashtra","Anil K"],
          ["S03","Bengaluru Tech Park","Bengaluru","Karnataka","Seema R"],["S04","Hyderabad Hub","Hyderabad","Telangana","Imran S"],
          ["S05","Delhi Plaza","Delhi","Delhi","Jyoti P"]]
pd.DataFrame(stores, columns=["store_id","store_name","city","state","store_manager"]).to_csv(f"{OUT}/stores.csv", index=False)

# ---- sales (5000 + messy)
rows = []
pp = dict(zip(p.product_id, p.unit_price))
for t in range(1, 5001):
    pid = random.choice(list(pp)); q = random.randint(1,6); up = pp[pid]
    d = date(2024,1,1)+timedelta(days=random.randint(0,729))
    disc = round(random.choice([0,0,0,0.05,0.1])*q*up,2)
    rows.append([f"T{t:06d}", f"C{random.randint(1,180):04d}", pid, random.choice(["S01","S02","S03","S04","S05"]),
                 d.isoformat(), q, up, disc, random.choice(["Cash","Card","UPI","Wallet"])])
s = pd.DataFrame(rows, columns=["transaction_id","customer_id","product_id","store_id","transaction_date","quantity","unit_price","discount","payment_mode"])
s = s.astype({"transaction_date":object,"quantity":object,"unit_price":object,"discount":object})
ix = random.sample(range(5000), 400)
for j,i in enumerate(ix[:60]):  s.loc[i,"quantity"] = random.choice([-2,-1,0])
for i in ix[60:110]: s.loc[i,"unit_price"] = random.choice([0,-50])
for i in ix[110:160]: s.loc[i,"discount"] = random.choice([-10, 999999])
for i in ix[160:200]: s.loc[i,"quantity"] = None
for i in ix[200:240]: s.loc[i,"unit_price"] = None
for i in ix[240:270]: s.loc[i,"discount"] = None
for i in ix[270:290]: s.loc[i,"customer_id"] = None
for i in ix[290:310]: s.loc[i,"product_id"] = "P999"          # orphan FK
for i in ix[310:325]: s.loc[i,"store_id"] = "S99"             # orphan FK
for i in ix[325:345]: s.loc[i,"customer_id"] = "C9999"        # orphan FK
for i in ix[345:380]:                                         # mixed date formats
    d = date.fromisoformat(s.loc[i,"transaction_date"])
    s.loc[i,"transaction_date"] = random.choice([d.strftime("%d-%m-%Y"), d.strftime("%m/%d/%Y")])
for i in ix[380:390]: s.loc[i,"transaction_date"] = random.choice(["2024-13-45","not a date",None])
for i in ix[390:400]: s.loc[i,"quantity"] = "two"             # bad dtype
dups = s.sample(60, random_state=1); s = pd.concat([s, dups], ignore_index=True)   # duplicate lines
s.loc[s.sample(20, random_state=2).index, "payment_mode"] = None
s.to_csv(f"{OUT}/sales.csv", index=False)
print("generated", len(c), len(p), len(stores), len(s))
