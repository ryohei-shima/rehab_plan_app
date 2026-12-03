import sqlite3
from flask import Flask, render_template, request, redirect, url_for, send_file, session
from excel_generator import generate_plan_excel

app = Flask(__name__)
# セッション情報を暗号化するための秘密鍵（任意の文字列）
app.secret_key = "rehab_plan_secret_key_okinawa"

# ログイン用アカウント設定（必要に応じてお好きな文字に変更できます）
STAFF_USER = "pt_staff"
STAFF_PASS = "rehab1234"

# すべてのページを開く前にログイン済みか自動チェックする処理
@app.before_request
def check_login():
    # ログイン画面とCSSファイルの読み込みだけはログイン前でも許可する
    if request.endpoint in ['login', 'static']:
        return
    # 未ログインなら強制的にログイン画面へ飛ばす
    if 'logged_in' not in session:
        return redirect(url_for('login'))

def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

# 1. 利用者一覧画面（検索・絞り込み対応！）
@app.route("/")
def index():
    # URLの検索パラメータを取得（例: /?keyword=沖縄&care_level=要介護2）
    keyword = request.args.get("keyword", "").strip()
    care_level = request.args.get("care_level", "").strip()

    conn = get_db_connection()
    query = "SELECT * FROM users WHERE 1=1"
    params = []

    if keyword:
        query += " AND name LIKE ?"
        params.append(f"%{keyword}%")
    if care_level:
        query += " AND care_level = ?"
        params.append(care_level)

    users = conn.execute(query, params).fetchall()
    conn.close()
    return render_template("index.html", users=users, keyword=keyword, care_level=care_level)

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

# 5. 評価・計画書詳細画面（今回追加！）
@app.route("/plan/<int:plan_id>")
def plan_detail(plan_id):
    conn = get_db_connection()
    plan = conn.execute('SELECT * FROM plans WHERE id = ?', (plan_id,)).fetchone()
    user = conn.execute('SELECT * FROM users WHERE id = ?', (plan['user_id'],)).fetchone()
    conn.close()
    return render_template("plan_detail.html", user=user, plan=plan)

# 6. Excel計画書ダウンロード機能（今回追加！）
@app.route("/plan/<int:plan_id>/download_excel")
def download_excel(plan_id):
    conn = get_db_connection()
    plan = conn.execute('SELECT * FROM plans WHERE id = ?', (plan_id,)).fetchone()
    user = conn.execute('SELECT * FROM users WHERE id = ?', (plan['user_id'],)).fetchone()
    conn.close()

    excel_file = generate_plan_excel(user, plan)
    filename = f"個別機能訓練計画書_{user['name']}_{plan['plan_date']}.xlsx"

    return send_file(
        excel_file,
        as_attachment=True,
        download_name=filename,
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

# 7. 評価・計画書の編集・更新機能（今回追加！）
@app.route("/plan/<int:plan_id>/edit", methods=["GET", "POST"])
def edit_plan(plan_id):
    conn = get_db_connection()
    plan = conn.execute('SELECT * FROM plans WHERE id = ?', (plan_id,)).fetchone()
    user = conn.execute('SELECT * FROM users WHERE id = ?', (plan['user_id'],)).fetchone()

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

        columns = ['plan_date'] + bi_keys + ['bi_total'] + fim_keys + ['fim_total',
                   'paralysis_side', 'brs_upper', 'brs_hand', 'brs_lower', 'tug_seconds', 'tug_note', 'rom_mmt_note',
                   'user_hope', 'long_goal', 'short_goal', 'program_1', 'program_2', 'program_3', 'precaution']
        values = [plan_date] + bi_vals + [bi_total] + fim_vals + [fim_total,
                  paralysis_side, brs_upper, brs_hand, brs_lower, tug_seconds, tug_note, rom_mmt_note,
                  user_hope, long_goal, short_goal, program_1, program_2, program_3, precaution, plan_id]

        set_clause = ', '.join([f"{col} = ?" for col in columns])
        conn.execute(f'UPDATE plans SET {set_clause} WHERE id = ?', values)
        conn.commit()
        conn.close()

        return redirect(url_for("plan_detail", plan_id=plan_id))

    conn.close()
    return render_template("edit_plan.html", user=user, plan=plan)

# 8. 利用者基本情報の編集機能（今回追加！）
@app.route("/user/<int:user_id>/edit", methods=["GET", "POST"])
def edit_user(user_id):
    conn = get_db_connection()
    user = conn.execute('SELECT * FROM users WHERE id = ?', (user_id,)).fetchone()

    if request.method == "POST":
        name = request.form["name"]
        age = request.form["age"]
        care_level = request.form["care_level"]
        medical_history = request.form["medical_history"]
        home_env = request.form["home_env"]

        conn.execute('''
            UPDATE users
            SET name = ?, age = ?, care_level = ?, medical_history = ?, home_env = ?
            WHERE id = ?
        ''', (name, age, care_level, medical_history, home_env, user_id))
        conn.commit()
        conn.close()
        return redirect(url_for("user_detail", user_id=user_id))

    conn.close()
    return render_template("edit_user.html", user=user)

# 9. 評価・計画書の削除機能（今回追加！）
@app.route("/plan/<int:plan_id>/delete", methods=["POST"])
def delete_plan(plan_id):
    conn = get_db_connection()
    plan = conn.execute('SELECT * FROM plans WHERE id = ?', (plan_id,)).fetchone()
    user_id = plan['user_id']

    conn.execute('DELETE FROM plans WHERE id = ?', (plan_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("user_detail", user_id=user_id))

# 10. ログイン・ログアウト機能（今回追加！）
@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        if username == STAFF_USER and password == STAFF_PASS:
            session['logged_in'] = True
            return redirect(url_for('index'))
        else:
            error = "ユーザー名またはパスワードが正しくありません。"
    return render_template("login.html", error=error)

@app.route("/logout")
def logout():
    session.pop('logged_in', None)
    return redirect(url_for('login'))

if __name__ == "__main__":
    app.run(debug=True)