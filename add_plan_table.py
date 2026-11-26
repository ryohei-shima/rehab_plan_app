import sqlite3

conn = sqlite3.connect('database.db')
cursor = conn.cursor()

# 一旦古いplansテーブルを削除して作り直す
cursor.execute('DROP TABLE IF EXISTS plans')

# PT専門評価項目（BI全10項目、FIM全18項目、BRS、TUG）を網羅したplansテーブルを作成
cursor.execute('''
CREATE TABLE plans (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    plan_date TEXT NOT NULL,

    -- 1. Barthel Index (BI) 全10項目 + 合計
    bi_feeding INTEGER DEFAULT 0,      -- 食事 (0, 5, 10)
    bi_transfer INTEGER DEFAULT 0,     -- 車椅子-ベッド移乗 (0, 5, 10, 15)
    bi_grooming INTEGER DEFAULT 0,     -- 整容 (0, 5)
    bi_toilet INTEGER DEFAULT 0,       -- トイレ動作 (0, 5, 10)
    bi_bathing INTEGER DEFAULT 0,      -- 入浴 (0, 5)
    bi_mobility INTEGER DEFAULT 0,     -- 移動 (0, 5, 10, 15)
    bi_stairs INTEGER DEFAULT 0,       -- 階段昇降 (0, 5, 10)
    bi_dressing INTEGER DEFAULT 0,     -- 更衣 (0, 5, 10)
    bi_bowels INTEGER DEFAULT 0,       -- 排便コントロール (0, 5, 10)
    bi_bladder INTEGER DEFAULT 0,      -- 排尿コントロール (0, 5, 10)
    bi_total INTEGER DEFAULT 0,        -- BI合計点 (100点満点)

    -- 2. FIM 全18項目 (1〜7点) + 合計
    -- 運動項目 (13項目)
    fim_eating INTEGER DEFAULT 1,          -- 食事
    fim_grooming INTEGER DEFAULT 1,        -- 整容
    fim_bathing INTEGER DEFAULT 1,         -- 清拭・入浴
    fim_dressing_upper INTEGER DEFAULT 1,  -- 更衣(上半身)
    fim_dressing_lower INTEGER DEFAULT 1,  -- 更衣(下半身)
    fim_toileting INTEGER DEFAULT 1,       -- トイレ動作
    fim_bladder INTEGER DEFAULT 1,         -- 排尿管理
    fim_bowel INTEGER DEFAULT 1,           -- 排便管理
    fim_transfer_bed INTEGER DEFAULT 1,    -- 移乗(ベッド・椅子・車椅子)
    fim_transfer_toilet INTEGER DEFAULT 1, -- 移乗(トイレ)
    fim_transfer_tub INTEGER DEFAULT 1,    -- 移乗(浴槽・シャワー)
    fim_locomotion INTEGER DEFAULT 1,      -- 移動(歩行・車椅子)
    fim_stairs INTEGER DEFAULT 1,          -- 階段
    -- 認知項目 (5項目)
    fim_comprehension INTEGER DEFAULT 1,   -- 理解
    fim_expression INTEGER DEFAULT 1,      -- 表出
    fim_social INTEGER DEFAULT 1,          -- 社会的交流
    fim_problem_solving INTEGER DEFAULT 1, -- 問題解決
    fim_memory INTEGER DEFAULT 1,          -- 記憶
    fim_total INTEGER DEFAULT 18,          -- FIM合計点 (126点満点)

    -- 3. 身体機能・運動機能評価 (BRS, TUG, ROM/MMT)
    paralysis_side TEXT,               -- 麻痺側 (なし / 右片麻痺 / 左片麻痺 / 両側)
    brs_upper TEXT,                    -- BRS 上肢 (Stage I〜VI)
    brs_hand TEXT,                     -- BRS 手指 (Stage I〜VI)
    brs_lower TEXT,                    -- BRS 下肢 (Stage I〜VI)
    tug_seconds REAL,                  -- TUG 秒数 (例: 14.5)
    tug_note TEXT,                     -- TUG 補助具・観察所見
    rom_mmt_note TEXT,                 -- ROM・MMT・バランス等の所見

    -- 4. 目標設定・機能訓練プログラム
    user_hope TEXT,                    -- 本人・家族の希望
    long_goal TEXT,                    -- 長期目標 (6ヶ月)
    short_goal TEXT,                   -- 短期目標 (3ヶ月)
    program_1 TEXT,                    -- 訓練プログラム1
    program_2 TEXT,                    -- 訓練プログラム2
    program_3 TEXT,                    -- 訓練プログラム3
    precaution TEXT,                   -- 訓練実施上の留意点・リスク管理

    FOREIGN KEY (user_id) REFERENCES users (id)
)
''')

conn.commit()
conn.close()
print("PT専門評価（BI全項目・FIM全項目・BRS・TUG）対応のplansテーブル作成完了！")