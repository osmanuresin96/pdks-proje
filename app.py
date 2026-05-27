from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
from datetime import datetime
import os

app = Flask(__name__)
app.secret_key = 'cok_gizli_anahtar_pdks_2026' # Bulutta bunu güçlü bir şifreyle değiştireceğiz
db_path = 'pdks_pro.db'

# --- GÜVENLİK ---
def init_db():
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS personeller (id INTEGER PRIMARY KEY, ad_soyad TEXT, maas REAL, mesai_baslangic TEXT, mesai_bitis TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS kayitlar (id INTEGER PRIMARY KEY, personel_id INTEGER, islem_tipi TEXT, tarih_saat TEXT, mesai_saati REAL, mesai_ucreti REAL)''')
    c.execute('''CREATE TABLE IF NOT EXISTS yoneticiler (id INTEGER PRIMARY KEY, kullanici_adi TEXT, sifre TEXT)''')
    c.execute("INSERT OR IGNORE INTO yoneticiler (kullanici_adi, sifre) VALUES ('admin', '123456')")
    conn.commit()
    conn.close()

@app.route('/')
def index():
    if 'logged_in' not in session: return render_template('login.html')
    
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    c.execute("SELECT p.id, p.ad_soyad, k.islem_tipi, k.tarih_saat, k.mesai_saati, k.mesai_ucreti FROM kayitlar k JOIN personeller p ON k.personel_id = p.id ORDER BY k.tarih_saat DESC")
    kayitlar = c.fetchall()
    c.execute("SELECT * FROM personeller")
    personeller = c.fetchall()
    conn.close()
    return render_template('index.html', kayitlar=kayitlar, personeller=personeller)

@app.route('/islem', methods=['POST'])
def islem():
    p_id = request.form['personel_id']
    tip = request.form['islem_tipi']
    # Kullanıcı tarih girmediyse şimdiki zamanı al
    tarih_str = request.form.get('tarih_saat') or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    tarih_obj = datetime.strptime(tarih_str, "%Y-%m-%d %H:%M:%S")

    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    c.execute("SELECT maas, mesai_bitis FROM personeller WHERE id=?", (p_id,))
    p = c.fetchone()
    
    mesai_s = 0.0
    mesai_u = 0.0
    
    if tip == 'Çıkış':
        bitis_saati = datetime.strptime(p[1], "%H:%M").replace(year=tarih_obj.year, month=tarih_obj.month, day=tarih_obj.day)
        if tarih_obj > bitis_saati:
            mesai_s = round((tarih_obj - bitis_saati).total_seconds() / 3600, 2)
            katsayi = 1.5 if tarih_obj.weekday() >= 5 else 1.0
            mesai_u = round(mesai_s * (p[0] / 225) * katsayi, 2)

    c.execute("INSERT INTO kayitlar (personel_id, islem_tipi, tarih_saat, mesai_saati, mesai_ucreti) VALUES (?, ?, ?, ?, ?)", 
              (p_id, tip, tarih_str, mesai_s, mesai_u))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

@app.route('/login', methods=['POST'])
def login():
    if request.form['sifre'] == '123456': # Bulutta daha güçlü olacak
        session['logged_in'] = True
    return redirect(url_for('index'))

if __name__ == '__main__':
    init_db()
    app.run(debug=True)