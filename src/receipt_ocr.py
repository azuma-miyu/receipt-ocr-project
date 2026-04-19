import google.generativeai as genai
import os
import time
from pathlib import Path
import PIL.Image
import openpyxl

genai.configure(api_key=os.environ.get("GEMINI_API_KEY"))
model = genai.GenerativeModel("gemini-2.5-flash")

BASE_DIR = Path(__file__).parent.parent
image_dir = BASE_DIR / "data" / "input"
output_excel = BASE_DIR / "data" / "output" / "receipt_data.xlsx"

processed_files = set()

if output_excel.exists():
    wb = openpyxl.load_workbook(output_excel)
    ws = wb.active
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[0]:
            processed_files.add(row[0])
else:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(["ファイル名", "日付", "支払先", "金額", "中項目", "小項目"])
    wb.save(output_excel)

all_images = list(image_dir.glob("*.jpg"))
unprocessed_files = [p for p in all_images if p.name not in processed_files]

batch_size = 100
batches = [unprocessed_files[i:i + batch_size] for i in range(0, len(unprocessed_files), batch_size)]

prompt = """Extract information from the provided receipt image and output it strictly as a single line of comma-separated values. 

Format: ファイル名,日付(YYYY/MM/DD),支払先,金額(数値のみ),中項目,小項目

Rules for extraction:
Category Mapping: You MUST classify the receipt into exactly one pair of "中項目" and "小項目" strictly based on the <CategoryList> below. Do NOT split the receipt for any specific items.
Strict Rule for "服": You MUST NOT classify the item as "服" unless the store is clearly an apparel store (e.g., UNIQLO) or the items are specifically clothing. For general hardware or supplies, use "道具".
Amount Anchor: Extract the EXACT final purchase amount next to "合計" or "お買上金額". 
WARNING (Anti-Misread): AI frequently misreads Japanese receipt fonts (e.g., misreading 0 as 9, 8 as 3, 6 as 5). You MUST visually double-check the shape of every single digit, especially the last digit. Cross-reference this number with the amount shown next to the payment method (e.g., "現金", "クレジット", "お預り") or other places on the receipt to guarantee 100% accuracy.
Amount Exclusion: You MUST absolutely IGNORE "預り金", "お預り金額" (amount tendered), and "釣銭" (change) as the final amount.
Payee for Railway/Subway: If the receipt is for transportation and contains both a company name and a station name, extract the company name as the Payee.
CRITICAL: Output ONLY the single comma-separated line. Do NOT output any additional text, explanations, formatting, or markdown blocks.

<CategoryList>
- 中項目: ロ：荷造運賃 (小項目: 切手, 郵便, 梱包資材)
- 中項目: 二：旅費交通費 (小項目: ガソリン, パーキング・駐車代, 高速, ETC, 電車)
- 中項目: ト：接待交際費 (小項目: 外食)
- 中項目: リ：修繕費 (小項目: 車検 [例: オートバックス], 修繕)
- 中項目: ヌ：消耗品費 (小項目: 道具 [例: ジョーシン, シマコーポレーション, 100均], 服 [例: ユニクロ])
- 中項目: レ：雑費 (小項目: 収入印紙)
- 中項目: その他 (小項目: スーパー, コンビニ, ドラッグストア, ホームセンター [例: コーナン, ビバホーム])
</CategoryList>"""

for batch in batches:
    contents = [prompt]
    images_to_close = []

    try:
        for img_path in batch:
            img = PIL.Image.open(img_path)
            img.thumbnail((800, 800))
            images_to_close.append(img)

            contents.append(f"ファイル名: {img_path.name}")
            contents.append(img)

        print(f"{len(batch)}枚の画像をAPIにまとめて送信中...")
        response = model.generate_content(contents)

        lines = response.text.strip().split("\n")
        success_count = 0

        for line in lines:
            if not line.strip():
                continue

            result = [x.strip() for x in line.split(",")]

            if len(result) == 6:
                ws.append(result)
                success_count += 1
                print(f"処理完了: {result[0]}")
            else:
                print(f"フォーマットエラー: {line}")

        wb.save(output_excel)
        print(f"--- バッチ処理完了 ({success_count}/{len(batch)}枚成功) ---")

        time.sleep(15)

    except Exception as e:
        print(f"バッチ処理中にエラー発生: {e}")
        time.sleep(20)

    finally:
        for img in images_to_close:
            img.close()
