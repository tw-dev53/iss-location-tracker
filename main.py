import urllib.request
import urllib.error
import json
from datetime import datetime
import time
import csv
import os

#1. 保存先ファイル(iss_log.csv)の場所をプログラムと同じフォルダに自動設定
base_dir = os.path.dirname(__file__)
csv_path = os.path.join(base_dir, "iss_log.csv")


#2. 通信先URLの準備
domein = "api.open-notify.org"
path = "/iss-now.json" 
url = "http://" + domein + path
#3. 観測回数の入力を受け取る
count = int(input("何回観測しますか？ (例: 3): "))

# 4. CSVファイルがまだ無ければ、最初に「見出し行」だけ作っておく
if not os.path.exists(csv_path):
    with open(csv_path, mode="w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["観測日時", "緯度", "経度"])


print("\n【国際宇宙ステーション（ISS）連続観測ログ】")
print("回数".ljust(5) + " | " + "観測日時".ljust(17) + " | " + "緯度".ljust(11) + " | " + "経度".ljust(11))
print("-" * 60)

# 5. 指定回数だけ観測し、画面表示とCSVへの追記保存を同時に行う
for i in range(1, count + 1):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # ★ここからエラー対策（Javaの try-catch に相当）
    try:
        # タイムアウトを5秒に設定（応答がない場合に永遠に待つのを防ぐ）
        with urllib.request.urlopen(url, timeout=5) as response:
            raw_data = response.read().decode("utf-8")

        data = json.loads(raw_data)
        latitude = data["iss_position"]["latitude"]
        longitude = data["iss_position"]["longitude"]

        # 画面の表に1行表示する
        print((str(i) + "回目").ljust(6) + " | " + now.ljust(20) + " | " + str(latitude).ljust(12) + " | " + str(longitude).ljust(12))

        # CSVファイルに1行追記する
        with open(csv_path, mode="a", encoding="utf-8-sig", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([now, latitude, longitude])

    except urllib.error.URLError as e:
        # ネット切断やサーバーダウンなど、通信エラーが起きた場合の処理
        print((str(i) + "回目").ljust(6) + " | " + now.ljust(20) + " | 【通信エラーのため取得スキップ】")
    except Exception as e:
        # その他の予期せぬエラーが起きた場合の処理
        print((str(i) + "回目").ljust(6) + " | " + now.ljust(20) + " | 【予期せぬエラー: " + str(e) + "】")

    # 最後の1回以外は3秒待つ
    if i < count:
        time.sleep(3)

print("-" * 60)
print("観測処理が完了しました！（データは iss_log.csv に保存されています）")
