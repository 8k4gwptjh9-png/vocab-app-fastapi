import os
from openai import OpenAI

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def generate_sentence(level: str):

    level_map = {
        "easy": "中学生レベル",
        "normal": "高校生レベル",
        "hard": "やや難しいレベル"
    }

    prompt = f"""
{level_map.get(level, "中学生レベル")}の英語の文と日本語訳を出してください。

条件：
- 英文1行
- 日本語訳1行
- それ以外は出力しない
"""

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "出力は2行のみ"},
                {"role": "user", "content": prompt}
            ]
        )

        text = response.choices[0].message.content.strip()
        lines = text.split("\n")

        sentence = lines[0] if len(lines) > 0 else ""
        translation = lines[1] if len(lines) > 1 else ""

        if not sentence or "Sure" in sentence:
            raise ValueError("不正な出力")

        return {"sentence": sentence, "translation": translation}

    except Exception:
        return {
            "sentence": "I like apples.",
            "translation": "私はリンゴが好きです。"
        }


def generate_meaning(word: str):

    prompt = f"英単語 '{word}' の意味を日本語で一言で答えてください。"

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "簡潔に答える"},
                {"role": "user", "content": prompt}
            ]
        )

        return {
            "word": word,
            "meaning": response.choices[0].message.content.strip()
        }

    except Exception:
        return {
            "word": word,
            "meaning": "取得失敗"
        }