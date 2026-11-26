import sqlite3
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

@app.route("/")
def index():
    conn = get_db_connection()
    users = conn.execute('SELECT * FROM users').fetchall()
    conn.close()
    return render_template("index.html", users=users)

@app.route("/create_user", methods=["GET", "POST"])
def create_user():
    if request.method == "POST":
        name = request.form["name"]
        age = request.form["age"]
        care_level = request.form["care_level"]
        medical_history = request.form["medical_history"]
        home_env = request.form["home_env"]

        conn = get_db_connection()
        conn.execute('''
            INSERT INTO users (name, age, care_level, medical_history, home_env, last_eval_date)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (name, age, care_level, medical_history, home_env, "未評価"))
        conn.commit()
        conn.close()
        return redirect(url_for("index"))

    return render_template("create_user.html")

@app.route("/user/<int:user_id>")
def user_detail(user_id):
    conn = get_db_connection()
    user = conn.execute('SELECT * FROM users WHERE id = ?', (user_id,)).fetchone()
    plans = conn.execute('SELECT * FROM plans WHERE user_id = ? ORDER BY plan_date DESC', (user_id,)).fetchall()
    conn.close()
    return render_template("user_detail.html", user=user, plans=plans)

@app.route("/user/<int:user_id>/create_plan", methods=["GET", "POST"])
def create_plan(user_id):
    conn = get_db_connection()
    user = conn.execute('SELECT * FROM users WHERE id = ?', (user_id,)).fetchone()

    if request.method == "POST":
        plan_date = request.form["plan_date"]

        bi_keys = ['bi_feeding', 'bi_transfer', 'bi_grooming', 'bi_toilet', 'bi_bathing',
                   'bi_mobility', 'bi_stairs', 'bi_dressing', 'bi_bowels', 'bi_bladder']
        bi_vals = [int(request.form.get(k, 0)) for k in bi_keys]
        bi_total = sum(bi_vals)

        fim_keys = ['fim_eating', 'fim_grooming', 'fim_bathing', 'fim_dressing_upper', 'fim_dressing_lower',
                    'fim_toileting', 'fim_bladder', 'fim_bowel', 'fim_transfer_bed', 'fim_transfer_toilet',
                    'fim_transfer_tub', 'fim_locomotion', 'fim_stairs',
                    'fim_comprehension', 'fim_expression', 'fim_social', 'fim_problem_solving', 'fim_memory']
        fim_vals = [int(request.form.get(k, 1)) for k in fim_keys]
        fim_total = sum(fim_vals)

        paralysis_side = request.form.get("paralysis_side", "麻痺なし")
        brs_upper = request.form.get("brs_upper", "-")
        brs_hand = request.form.get("brs_hand", "-")
        brs_lower = request.form.get("brs_lower", "-")
        tug_raw = request.form.get("tug_seconds", "")
        tug_seconds = float(tug_raw) if tug_raw else None
        tug_note = request.form.get("tug_note", "")
        rom_mmt_note = request.form.get("rom_mmt_note", "")

        user_hope = request.form.get("user_hope", "")
        long_goal = request.form.get("long_goal", "")
        short_goal = request.form.get("short_goal", "")
        program_1 = request.form.get("program_1", "")
        program_2 = request.form.get("program_2", "")
        program_3 = request.form.get("program_3", "")
        precaution = request.form.get("precaution", "")

        columns = ['user_id', 'plan_date'] + bi_keys + ['bi_total'] + fim_keys + ['fim_total',
                   'paralysis_side', 'brs_upper', 'brs_hand', 'brs_lower', 'tug_seconds', 'tug_note', 'rom_mmt_note',
                   'user_hope', 'long_goal', 'short_goal', 'program_1', 'program_2', 'program_3', 'precaution']
        values = [user_id, plan_date] + bi_vals + [bi_total] + fim_vals + [fim_total,
                  paralysis_side, brs_upper, brs_hand, brs_lower, tug_seconds, tug_note, rom_mmt_note,
                  user_hope, long_goal, short_goal, program_1, program_2, program_3, precaution]

        placeholders = ', '.join(['?'] * len(values))
        col_str = ', '.join(columns)
        conn.execute(f'INSERT INTO plans ({col_str}) VALUES ({placeholders})', values)

        conn.execute('UPDATE users SET last_eval_date = ? WHERE id = ?', (plan_date, user_id))
        conn.commit()
        conn.close()

        return redirect(url_for("user_detail", user_id=user_id))

    conn.close()
    return render_template("create_plan.html", user=user)

if __name__ == "__main__":
    app.run(debug=True)