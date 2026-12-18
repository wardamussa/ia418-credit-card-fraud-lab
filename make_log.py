"""Creates data/transactions_log.csv and data/bin_table.csv.

The Kaggle/ULB dataset hides every field except Time and Amount (V1-V28 are PCA
components), so it has no card number, IP, location or merchant category.
This script SIMULATES a log that has them. All cards and banks are fictional, and
all IP addresses are in ranges reserved for testing (RFC 5737 and RFC 2544).
"""
import numpy as np, pandas as pd
rng = np.random.default_rng(418)

BINS = pd.DataFrame([
 ("40000001","Visa","Demo Bank Tanzania","TZ","Debit"),
 ("40000002","Visa","Demo Bank Kenya","KE","Debit"),
 ("40000003","Visa","Demo Bank UK","GB","Credit"),
 ("40000004","Visa","Demo Bank USA","US","Credit"),
 ("22230031","Mastercard","Demo Bank South Africa","ZA","Credit"),
 ("55555555","Mastercard","Demo Bank Germany","DE","Credit")],
 columns=["bin","network","issuer","bin_country","card_type"])
CITY = {"TZ":("Dar es Salaam",-6.79,39.21),"KE":("Nairobi",-1.29,36.82),"GB":("London",51.51,-0.13),
        "US":("New York",40.71,-74.01),"ZA":("Johannesburg",-26.20,28.05),"DE":("Berlin",52.52,13.40),
        "RU":("Moscow",55.76,37.62),"BR":("Sao Paulo",-23.55,-46.63),"VN":("Hanoi",21.03,105.85)}
MCC = {5411:("Grocery",35),5812:("Restaurants",25),5541:("Fuel",40),5311:("Department store",70),
       4814:("Telecom",12),5815:("Digital goods",10),5732:("Electronics",220),4511:("Airlines",350),
       5944:("Jewellery",400),6051:("Crypto/quasi-cash",300),7995:("Gambling",90)}
P = np.array([26,18,13,13,11,9,4,3,1,1,1])/100
CODES = list(MCC)

def luhn_digit(body):
    s = 0
    for i, c in enumerate(reversed(body)):
        d = int(c)*(2 if i % 2 == 0 else 1)
        s += d-9 if d > 9 else d
    return str((10-s % 10) % 10)
def make_pan(b): 
    body = b+"".join(map(str, rng.integers(0,10,7)))
    return body+luhn_digit(body)

rows = []
def add(ts, pan, country, amt, mcc, ch, ip, avs, cvv, ok, label):
    c, la, lo = CITY[country]
    rows.append((ts,pan,pan[:8],round(float(amt),2),mcc,MCC[mcc][0],ch,ip,country,c,la,lo,avs,cvv,ok,label))

start = pd.Timestamp("2026-11-01")
cards = []
for i in range(1200):
    b = BINS.iloc[rng.choice(6, p=[.35,.2,.15,.12,.1,.08])]
    cards.append((make_pan(b.bin), b.bin_country, f"198.18.{i//250}.{i%250+1}"))

# ---- normal customers, including honest travellers and typing mistakes
for pan, home, ip in cards:
    n = rng.poisson(15)
    secs = np.sort(rng.uniform(0, 14*86400, n))
    trip = rng.choice([c for c in CITY if c != home]) if rng.random() < .06 else None
    t0 = rng.uniform(3,10)*86400
    for s in secs:
        # shift most purchases into the daytime
        day, h = int(s//86400), (rng.normal(14,4) % 24)
        ts = start+pd.Timedelta(seconds=int(day*86400+h*3600))
        mcc = int(rng.choice(CODES, p=P))
        away = trip and t0 < day*86400 < t0+3*86400
        ch = "CNP" if mcc in (5815,4814,4511,6051,7995) or rng.random()<.2 else "CP"
        use_ip = f"198.19.{rng.integers(0,40)}.{rng.integers(1,250)}" if away else ip
        add(ts,pan,trip if away else home,max(.5,rng.lognormal(np.log(MCC[mcc][1]),.7)),mcc,ch,use_ip,
            rng.random()>.03,rng.random()>.015,rng.random()>.04,"legit")

# ---- attack 1: card testing (BIN attack from a botnet), 9 Nov 02:10-02:50
bots = [f"{n}.{h}" for n in ("192.0.2","198.51.100","203.0.113") for h in range(10,50)]
t = pd.Timestamp("2026-11-09 02:10")
base, live = 4000000355182000, []
for k in range(420):
    pan = str(base+k)
    valid = luhn_digit(pan[:-1]) == pan[-1]
    ok = valid and rng.random() < .40
    if ok: live.append(pan)
    add(t+pd.Timedelta(seconds=int(rng.uniform(0,2400))),pan,str(rng.choice(["RU","BR","VN"])),
        rng.uniform(.5,2),5815,"CNP",str(rng.choice(bots)),rng.random()<.1,rng.random()<.15,ok,"card_testing")

# ---- attack 2: card-not-present cash-out on the cards that worked, 9-10 Nov
for pan in live:
    for _ in range(rng.integers(2,6)):
        add(pd.Timestamp("2026-11-09 04:00")+pd.Timedelta(seconds=int(rng.uniform(0,30*3600))),pan,
            str(rng.choice(["RU","BR","VN"])),rng.uniform(150,900),int(rng.choice([5732,5944,6051])),"CNP",
            str(rng.choice(bots)),rng.random()<.2,rng.random()<.8,rng.random()<.7,"cnp_fraud")

# ---- attack 3: account takeover of 15 real customers, 11-12 Nov
for j in rng.choice(len(cards),15,replace=False):
    pan, home, ip = cards[j]
    t = pd.Timestamp("2026-11-11 09:00")+pd.Timedelta(seconds=int(rng.uniform(0,30*3600)))
    add(t,pan,home,rng.uniform(5,40),5411,"CP",ip,True,True,True,"legit")
    away = str(rng.choice(["RU","BR","VN"])); aip = f"203.0.113.{rng.integers(100,130)}"
    for _ in range(rng.integers(3,6)):
        t += pd.Timedelta(minutes=int(rng.integers(8,35)))
        add(t,pan,away,rng.uniform(250,1500),int(rng.choice([6051,5944,7995,5732])),"CNP",aip,
            rng.random()<.6,rng.random()<.95,rng.random()<.8,"account_takeover")

df = pd.DataFrame(rows,columns="timestamp card_number bin amount mcc merchant_category channel ip ip_country city lat lon avs_match cvv_match approved label".split())
df = df.sort_values("timestamp").reset_index(drop=True)
df.insert(0,"txn_id",df.index+1)
df.to_csv("data/transactions_log.csv",index=False); BINS.to_csv("data/bin_table.csv",index=False)
print("SIMULATED log written:",len(df),"transactions"); print(df.label.value_counts().to_string())
