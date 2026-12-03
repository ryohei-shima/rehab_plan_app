import io
import openpyxl
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill

def generate_plan_excel(user, plan):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "個別機能訓練計画書"

    # A4縦・1ページに収まる印刷設定
    ws.page_setup.orientation = ws.ORIENTATION_PORTRAIT
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 1

    # スタイル定義
    font_title = Font(name="Meiryo", size=16, bold=True)
    font_header = Font(name="Meiryo", size=10, bold=True, color="1E3A8A")
    font_bold = Font(name="Meiryo", size=10, bold=True)
    font_normal = Font(name="Meiryo", size=10)

    fill_header = PatternFill(start_color="DBEAFE", end_color="DBEAFE", fill_type="solid")
    fill_sub = PatternFill(start_color="F1F5F9", end_color="F1F5F9", fill_type="solid")

    thin = Side(border_style="thin", color="64748B")
    border_box = Border(left=thin, right=thin, top=thin, bottom=thin)

    align_center = Alignment(horizontal="center", vertical="center", wrap_text=True)
    align_left = Alignment(horizontal="left", vertical="center", wrap_text=True)

    # 列幅の調整（A〜F列）
    col_widths = {'A': 18, 'B': 18, 'C': 16, 'D': 18, 'E': 16, 'F': 22}
    for col, width in col_widths.items():
        ws.column_dimensions[col].width = width

    # タイトル・作成日
    ws.merge_cells("A1:F1")
    ws["A1"] = "個別機能訓練計画書"
    ws["A1"].font = font_title
    ws["A1"].alignment = align_center
    ws.row_dimensions[1].height = 30

    ws["E2"] = "計画作成日："
    ws["E2"].font = font_bold
    ws["E2"].alignment = Alignment(horizontal="right", vertical="center")
    ws["F2"] = plan["plan_date"]
    ws["F2"].font = font_normal
    ws["F2"].alignment = align_center

    # 1. 利用者基本情報
    ws.merge_cells("A3:F3")
    ws["A3"] = "1. 利用者基本情報・リスク管理"
    ws["A3"].font = font_header
    ws["A3"].fill = fill_header

    ws["A4"] = "氏名"
    ws["B4"] = f"{user['name']} 様"
    ws["C4"] = "年齢"
    ws["D4"] = f"{user['age']} 歳"
    ws["E4"] = "要介護度"
    ws["F4"] = user["care_level"]

    ws["A5"] = "既往歴・合併症"
    ws.merge_cells("B5:F5")
    ws["B5"] = user["medical_history"] or "特記なし"
    ws.row_dimensions[5].height = 28

    ws["A6"] = "居宅環境・生活状況"
    ws.merge_cells("B6:F6")
    ws["B6"] = user["home_env"] or "特記なし"
    ws.row_dimensions[6].height = 28
    # 2. 身体機能・ADL評価結果
    ws.merge_cells("A8:F8")
    ws["A8"] = "2. 身体機能・ADL評価結果"
    ws["A8"].font = font_header
    ws["A8"].fill = fill_header

    ws["A9"] = "Barthel Index"
    ws["B9"] = f"{plan['bi_total']} / 100 点"
    ws["C9"] = "FIM 合計点"
    ws["D9"] = f"{plan['fim_total']} / 126 点"
    ws["E9"] = "TUG 計測結果"
    ws["F9"] = f"{plan['tug_seconds']} 秒" if plan["tug_seconds"] else "未実施"

    brs_text = plan["paralysis_side"]
    if plan["paralysis_side"] != "麻痺なし":
        brs_text += f"（上肢:{plan['brs_upper']} / 手指:{plan['brs_hand']} / 下肢:{plan['brs_lower']}）"

    ws["A10"] = "片麻痺(BRS)"
    ws.merge_cells("B10:C10")
    ws["B10"] = brs_text
    ws["D10"] = "TUG補助具・所見"
    ws.merge_cells("E10:F10")
    ws["E10"] = plan["tug_note"] or "-"
    ws.row_dimensions[10].height = 26

    ws["A11"] = "ROM・MMT・バランス所見"
    ws.merge_cells("B11:F11")
    ws["B11"] = plan["rom_mmt_note"] or "特記なし"
    ws.row_dimensions[11].height = 38

    # 3. 目標設定
    ws.merge_cells("A13:F13")
    ws["A13"] = "3. 目標設定"
    ws["A13"].font = font_header
    ws["A13"].fill = fill_header

    ws["A14"] = "本人・家族の希望"
    ws.merge_cells("B14:F14")
    ws["B14"] = plan["user_hope"] or "記載なし"
    ws.row_dimensions[14].height = 28

    ws["A15"] = "長期目標（6ヶ月）"
    ws.merge_cells("B15:F15")
    ws["B15"] = plan["long_goal"] or "記載なし"
    ws.row_dimensions[15].height = 28

    ws["A16"] = "短期目標（3ヶ月）"
    ws.merge_cells("B16:F16")
    ws["B16"] = plan["short_goal"]
    ws.row_dimensions[16].height = 28

    # 4. 個別機能訓練プログラム
    ws.merge_cells("A18:F18")
    ws["A18"] = "4. 個別機能訓練プログラム"
    ws["A18"].font = font_header
    ws["A18"].fill = fill_header

    programs = [
        ("プログラム ①", plan["program_1"]),
        ("プログラム ②", plan["program_2"]),
        ("プログラム ③", plan["program_3"]),
    ]
    for idx, (label, content) in enumerate(programs, start=19):
        ws[f"A{idx}"] = label
        ws.merge_cells(f"B{idx}:F{idx}")
        ws[f"B{idx}"] = content or "-"
        ws.row_dimensions[idx].height = 28

    ws["A22"] = "実施上の留意点"
    ws.merge_cells("B22:F22")
    ws["B22"] = plan["precaution"] or "特記なし"
    ws.row_dimensions[22].height = 36

    # 署名欄
    ws["A24"] = "説明日：　　　　年　　月　　日"
    ws["D24"] = "作成者（理学療法士）："
    ws["A25"] = "上記計画の内容について説明を受け、同意いたしました。　　利用者・家族署名：　　　　　　　　　　　印"

    # 表全体の罫線とフォント適用
    label_cells = ["A4", "C4", "E4", "A5", "A6", "A9", "C9", "E9", "A10", "D10", "A11", "A14", "A15", "A16", "A19", "A20", "A21", "A22"]
    target_rows = list((4, 5, 6, 9, 10, 11, 14, 15, 16, 19, 20, 21, 22))
    tall_rows = list((5, 6, 10, 11, 14, 15, 16, 19, 20, 21, 22))
    for row in target_rows:
        if row not in tall_rows:
            ws.row_dimensions[row].height = 24
        for col in ["A", "B", "C", "D", "E", "F"]:
            cell = ws[f"{col}{row}"]
            cell.border = border_box
            if f"{col}{row}" in label_cells:
                cell.font = font_bold
                cell.fill = fill_sub
                cell.alignment = align_center
            else:
                cell.font = font_normal
                cell.alignment = align_left

    # メモリ上にExcelファイルを書き出して返す
    output = io.BytesIO()
    wb.save(output)
    output.seek(0)
    return output