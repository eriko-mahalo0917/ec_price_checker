# 【Python初学者】楽天価格チェッカーを作ってみた ⑥ ― ポップアップUI（popup.py）

## はじめに

Python学習中のえりこです。今回は **`utils/popup.py`** の解説です。

ターミナルの文字入力ではなく、**GUIのポップアップウィンドウ**でキーワードを入力できるようにしたファイルです。Pythonに標準で入っている `tkinter` ライブラリを使っています。

---

## 🎯 本日のゴール

- `tkinter` で基本的なウィンドウとウィジェット（部品）を作れるようになる
- `@staticmethod` の意味を理解する
- イベント（ボタンクリック・Enterキー）の処理の仕組みを理解する

---

## 完成したコード

```python
import tkinter as tk
from tkinter import messagebox


class PopupManager:

    # -----------------------
    # 1つ目のフロー
    # キーワード入力ダイアログを表示する
    # OKを押したら入力文字列を返す
    # キャンセル・×ボタンは ValueError を送出する
    # -----------------------
    @staticmethod
    def ask_keywords() -> str:
        root = tk.Tk()
        root.withdraw()  # メインウィンドウは非表示

        # ダイアログウィンドウを作成
        dialog = tk.Toplevel(root)
        dialog.title("楽天価格チェッカー")
        dialog.resizable(False, False)  # サイズ変更不可
        dialog.grab_set()               # ダイアログが閉じるまで他の操作をブロック

        # ウィンドウを画面中央に配置
        dialog.update_idletasks()
        w, h = 380, 170
        x = (dialog.winfo_screenwidth()  - w) // 2
        y = (dialog.winfo_screenheight() - h) // 2
        dialog.geometry(f"{w}x{h}+{x}+{y}")

        # ラベル（説明文）
        tk.Label(
            dialog,
            text="検索キーワードを入力してください。\nAND検索はカンマ区切りで入力できます。\n例）キーワード1,キーワード2",
            justify="left",
            padx=16,
            pady=10,
        ).pack(anchor="w")

        # 入力欄
        entry_var = tk.StringVar()
        entry = tk.Entry(dialog, textvariable=entry_var, width=42)
        entry.pack(padx=16, pady=(0, 12))
        entry.focus_set()  # 起動直後にカーソルをここに置く

        # OKとキャンセルの結果を保持する辞書
        result: dict = {"value": None, "cancelled": True}

        # OKボタンが押されたときの処理
        def on_ok(event=None):
            value = entry_var.get().strip()
            if not value:
                messagebox.showwarning("入力エラー", "キーワードを入力してください。", parent=dialog)
                return
            result["value"]     = value
            result["cancelled"] = False
            dialog.destroy()

        # キャンセルボタンが押されたときの処理
        def on_cancel():
            dialog.destroy()

        # EnterキーでもOKできる
        entry.bind("<Return>", on_ok)
        # ×ボタンはキャンセルと同じ動作
        dialog.protocol("WM_DELETE_WINDOW", on_cancel)

        # ボタン行
        btn_frame = tk.Frame(dialog)
        btn_frame.pack()
        tk.Button(btn_frame, text="キャンセル", width=10, command=on_cancel).pack(side="left", padx=8)
        tk.Button(btn_frame, text="OK",         width=10, command=on_ok, default="active").pack(side="left", padx=8)

        root.wait_window(dialog)  # ダイアログが閉じるまで待つ
        root.destroy()

        if result["cancelled"]:
            raise ValueError("キーワード入力がキャンセルされました。")

        return result["value"]

    # -----------------------
    # 2つ目のフロー
    # 処理完了のポップアップを表示する
    # -----------------------
    @staticmethod
    def show_complete(filepath: str) -> None:
        root = tk.Tk()
        root.withdraw()
        messagebox.showinfo("完了", f"CSVの保存が完了しました。\n\n{filepath}")
        root.destroy()

    # -----------------------
    # エラーをポップアップで表示する
    # -----------------------
    @staticmethod
    def show_error(message: str) -> None:
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("エラー", message)
        root.destroy()
```

---

## コードの詳細解説

### ① @staticmethod とは

```python
@staticmethod
def ask_keywords() -> str:
```

通常のメソッドは `self`（インスタンス）を必要とします。`@staticmethod` をつけると、`self` なしで定義でき、インスタンスを作らなくても直接クラス名から呼べます。

```python
# 通常のメソッドの呼び方
popup = PopupManager()
popup.ask_keywords()

# @staticmethod の呼び方（インスタンス不要）
PopupManager.ask_keywords()
```

`PopupManager` はウィンドウを表示するだけで、内部に状態（変数）を持たないため `@staticmethod` が適しています。

---

### ② tkinter の基本ウィジェット

`tkinter` はPython標準のGUIライブラリです。画面に表示する部品を**ウィジェット**と呼びます。

| ウィジェット | 役割 |
|---|---|
| `tk.Tk()` | メインウィンドウ（親）を作る |
| `tk.Toplevel()` | 子ウィンドウ（ダイアログ）を作る |
| `tk.Label()` | テキストを表示する |
| `tk.Entry()` | 1行テキスト入力欄 |
| `tk.Button()` | ボタン |
| `tk.Frame()` | 複数ウィジェットをまとめるコンテナ |

```python
# ウィジェットはこの順番で作る
# 1. 親ウィンドウを作る
root = tk.Tk()

# 2. 親を隠す（ダイアログだけ表示するため）
root.withdraw()

# 3. 子ウィンドウ（ダイアログ）を作る
dialog = tk.Toplevel(root)
```

---

### ③ ウィンドウを画面中央に配置する

```python
dialog.update_idletasks()
w, h = 380, 170
x = (dialog.winfo_screenwidth()  - w) // 2
y = (dialog.winfo_screenheight() - h) // 2
dialog.geometry(f"{w}x{h}+{x}+{y}")
```

`winfo_screenwidth()` と `winfo_screenheight()` は画面の解像度（幅・高さ）を取得します。ウィンドウの幅・高さを引いて2で割ると、中央に置くための座標が計算できます。

`geometry("幅x高さ+X座標+Y座標")` でウィンドウのサイズと位置を指定します。

---

### ④ StringVar でテキスト入力欄と連動させる

```python
entry_var = tk.StringVar()
entry = tk.Entry(dialog, textvariable=entry_var, width=42)
```

`tk.StringVar()` はtkinterの特別な文字列変数です。`textvariable` に渡すと、入力欄の内容が自動的にこの変数と同期されます。

```python
# 入力欄の内容を取り出す
value = entry_var.get()  # ユーザーが入力した文字列を取得
```

---

### ⑤ 辞書で関数の外に値を渡す

```python
result: dict = {"value": None, "cancelled": True}

def on_ok(event=None):
    result["value"]     = value
    result["cancelled"] = False
    dialog.destroy()
```

`on_ok()` はダイアログの内側で定義された関数ですが、外側の `result` 辞書を書き換えることができます（クロージャという仕組みです）。

ダイアログが閉じた後、`result` を参照することで「OKが押されたかキャンセルされたか」と「入力値」を取り出せます。

```python
if result["cancelled"]:
    raise ValueError("キャンセルされました")  # エラーとして処理
return result["value"]                        # 入力値を返す
```

---

### ⑥ イベントのバインド

```python
# Enterキーを押したら on_ok を実行
entry.bind("<Return>", on_ok)

# ×ボタンを押したら on_cancel を実行
dialog.protocol("WM_DELETE_WINDOW", on_cancel)
```

`.bind()` は「〇〇のイベントが起きたらこの関数を呼んで」という設定です。`"<Return>"` はEnterキーを指します。

`.protocol("WM_DELETE_WINDOW", ...)` は「ウィンドウの×ボタンが押されたとき」の処理を指定します。これを設定しないと、×を押してもウィンドウが閉じない場合があります。

---

### ⑦ messagebox で簡単なポップアップ

```python
from tkinter import messagebox

# 情報ダイアログ
messagebox.showinfo("タイトル", "メッセージ")

# 警告ダイアログ
messagebox.showwarning("タイトル", "メッセージ")

# エラーダイアログ
messagebox.showerror("タイトル", "メッセージ")
```

`messagebox` は1行で呼べる便利なダイアログです。完了通知やエラー表示など、シンプルなポップアップはこれで十分です。

---

### ⑧ root.wait_window() で処理を待つ

```python
root.wait_window(dialog)  # ダイアログが閉じるまでここで待つ
root.destroy()
```

`wait_window()` を使うことで、ダイアログが閉じられるまで次の処理に進まないようにしています。ダイアログが閉じたら `root.destroy()` でメインウィンドウも破棄します。

---

## まとめ

| 学んだこと | ポイント |
|---|---|
| `@staticmethod` | インスタンス不要で呼べるメソッド |
| tkinter の基本構造 | `Tk()` → `Toplevel()` → ウィジェット → `.pack()` |
| `StringVar` | 入力欄とプログラムを連動させる変数 |
| イベントのバインド | `.bind()` でキーやクリックに処理を紐づける |
| `protocol("WM_DELETE_WINDOW")` | ×ボタンの動作をカスタマイズする |
| クロージャ（辞書経由） | 内側の関数から外側の変数を書き換えるテクニック |
| `messagebox` | 1行で呼べるシンプルなポップアップ |

次回は **`utils/path_helper.py` と `config.py`**（パス管理と設定値）を解説します！

---

*シリーズ一覧*
- ① プロジェクト全体像とフォルダ構成
- ② 楽天APIリクエスト（rakuten_api.py）
- ③ フィルタリング・並び替え（price_list_builder.py）
- ④ 統計計算（price_stats.py）
- ⑤ CSV保存（csv_saver.py）
- **⑥ ポップアップUI（popup.py）** ← 今回
- ⑦ パス管理・設定（path_helper.py & config.py）
- ⑧ 全体統括（main_flow.py）
