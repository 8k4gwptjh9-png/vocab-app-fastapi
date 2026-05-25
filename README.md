# 英単語学習アプリ（FastAPI + AI）

## ■ 概要
AIを活用した英単語学習Webアプリです。 
AIによる英文生成、任意の単語の保存・またSM-2アルゴリズムによる復習機能を実装しています

---

## ■ アプリの目的
英単語学習の効率化を目的とし、
そのために以下のような工夫がされています

- AIによる自然な英文を容易に生成
- 単語毎に区切り、保存出来る
- SM-2アルゴリズムによる最適な復習間隔

---

## ■ 画面イメージ

### 探索モード
![探索モード](./images/explore.gif)

### 復習モード
![復習モード](./images/review.gif)

### 辞書モード
![辞書モード](./images/dictionary.gif)

---

## ■ ER図

```mermaid
erDiagram
    WORDS {
        int id PK
        string word
        string meaning
        int repetition
        int interval
        float easiness
        datetime next_review
    }
```

---

## ■ 画面遷移

```mermaid
flowchart TD
    A[トップ画面] --> B[探索モード]
    A --> C[復習モード]
    A --> D[辞書モード]

    B -->|単語クリック| E[意味取得]
    E -->|保存| F[DB登録]

    C --> G[問題表示]
    G --> H[答え表示]
    H --> I[評価入力]
    I --> J[SM-2更新]

    D --> K[単語一覧]
    K --> L[削除]
```

---

## ■ 機能一覧

### ・探索モード
- AIが英文と日本語訳を生成
- 単語をクリックして保存
- 意味をその場で取得

### ・復習モード
- SM-2アルゴリズムによる出題
- 習熟度に応じて復習間隔を自動調整
- 復習完了時に終了表示

### ・辞書モード
- 保存単語一覧表示
- 習熟度の可視化
- 削除機能

---

## ■ 技術スタック
- Python（FastAPI）
- SQLite
- SQLAlchemy
- OpenAI API
- HTML / JavaScript

---

## ■ 工夫した点

### ① SM-2アルゴリズムの実装
- repetitionに応じた間隔調整を実装
- easiness factorによる難易度選択・調整
- 効率的な復習サイクルを実現

---

### ② datetimeのバグ対策
- timezone-aware datetimeで統一
- next_review判定のズレを防止

---

### ③ AI出力の安定化
- 出力フォーマット依存を排除
- 不正出力時はフォールバックを実装

---

### ④ 復習ロジックの改善
- 復習対象をリストで取得（キュー方式）
- 同じ単語が連続で出ない設計

---

## ■ セットアップ方法

```Bash
git clone <https://github.com/8k4gwptjh9-png/vocab-app-fastapi.git>
cd vocab_app

python -m venv venv

# Mac / Linux
source venv/bin/activate

# Windows
venv\Scripts\activate

pip install -r requirements.txt
```

---

## ■ 環境変数

### 本アプリはOpenAI APIを使用しています。
利用にはAPIキーの設定が必要です。
プロジェクト直下に .env ファイルを作成し、以下を設定してください：

```env
OPENAI_API_KEY=your_api_key_here
```

## ■ 起動方法
```Bash
uvicorn app.main:app --reload
```

###ブラウザで：
http://localhost:8000/ui
