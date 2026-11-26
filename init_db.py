import sqlite3

# データベースファイルに接続（ファイルがなければ自動作成される）
conn = sqlite3.connect('database.db')
cursor = conn.cursor()

# 1. 利用者テーブル（users）の作成
cursor.execute('''
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    age INTEGER NOT NULL,
    care_level TEXT NOT NULL,
    medical_history TEXT,
    home_env TEXT,
    last_eval_date TEXT
)
''')

# 2. 最初のテストデータ3件を登録（すでにデータがあれば重複登録しない）
cursor.execute('SELECT COUNT(*) FROM users')
if cursor.fetchone()[0] == 0:
    sample_users = [
        ('山田 太郎', 82, '要介護2', '脳梗塞後遺症(左片麻痺)、高血圧', '持ち家（玄関に段差2段）', '2026-11-01'),
        ('佐藤 花子', 78, '要介護1', '変形性膝関節症、骨粗鬆症', 'マンション（エレベーター有）', '2026-10-15'),
        ('鈴木 一郎', 85, '要介護3', 'パーキンソン病、腰部脊柱管狭窄症', '持ち家（廊下に手すり設置済）', '未評価')
    ]
    cursor.executemany('''
        INSERT INTO users (name, age, care_level, medical_history, home_env, last_eval_date)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', sample_users)
    print("テストデータを3件登録しました！")

# 変更を確定して接続を閉じる（Javaのcommitとcloseと同じ）
conn.commit()
conn.close()
print("データベースの初期化が完了しました。")