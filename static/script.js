let selectedWord = null;
let currentWordId = null;

// -------------------------
// 探索モード
// -------------------------

async function getSentence() {
    const level = document.getElementById("level").value;

    const res = await fetch(`/explore?level=${level}`);
    const data = await res.json();

    displaySentence(data.sentence);
    document.getElementById("translation").textContent = data.translation;
}

function displaySentence(sentence) {
    const container = document.getElementById("sentence");
    container.innerHTML = "";

    const words = sentence.split(" ");

    words.forEach(word => {
        const span = document.createElement("span");
        span.textContent = word + " ";
        span.classList.add("word");

        span.onclick = () => selectWord(span, word);

        container.appendChild(span);
    });
}

async function selectWord(element, word) {

    if (selectedWord === word) return;

    document.querySelectorAll(".word").forEach(el => {
        el.classList.remove("selected");
    });

    element.classList.add("selected");

    selectedWord = word;
    document.getElementById("selectedWord").textContent = word;

    document.getElementById("meaning").textContent = "取得中...";

    try {
        const res = await fetch("/meaning?word=" + word);
        const data = await res.json();

        document.getElementById("meaning").textContent = data.meaning;
    } catch (e) {
        document.getElementById("meaning").textContent = "取得失敗";
        console.error(e);
    }
}

async function saveWord() {
    if (!selectedWord) {
        alert("単語を選択してください");
        return;
    }

    await fetch("/words/auto", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            word: selectedWord
        })
    });

    document.getElementById("meaning").textContent = "保存しました！";

    selectedWord = null;
    document.getElementById("selectedWord").textContent = "なし";
    document.getElementById("meaning").textContent = "---";
}


// -------------------------
// 復習モード
// -------------------------

async function startReview() {
    document.getElementById("reviewArea").style.display = "block";
    document.getElementById("reviewStatus").textContent = "";
    await loadReview();
}

async function loadReview() {
    try {
        const res = await fetch("/review");
        const data = await res.json();

        // 終了判定（最優先）
        if (data.message) {
            currentWordId = null;

            document.getElementById("reviewStatus").textContent = data.message;
            document.getElementById("reviewArea").style.display = "none";

            return; 
        }

        // 通常処理
        currentWordId = data.id;

        document.getElementById("reviewWord").textContent = data.word;
        document.getElementById("reviewMeaning").textContent = data.meaning;

        document.getElementById("reviewMeaning").style.display = "none";
        document.getElementById("reviewButtons").style.display = "none";

    } catch (e) {
        console.error(e);
        alert("復習の取得に失敗しました");
    }
}

function showAnswer() {
    document.getElementById("reviewMeaning").style.display = "block";
    document.getElementById("reviewButtons").style.display = "block";
}

async function submitReview(score) {

    if (!currentWordId) {
        alert("復習は終了しています");
        return;
    }

    try {
        await fetch(`/review/${currentWordId}`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                quality: score
            })
        });

        await loadReview();

    } catch (e) {
        console.error(e);
        alert("送信に失敗しました");
    }
}


// -------------------------
// 辞書モード
// -------------------------

async function loadWords() {
    const res = await fetch("/words");
    const data = await res.json();

    const container = document.getElementById("wordList");
    container.innerHTML = "";

    data.forEach(word => {
        const div = document.createElement("div");

        div.style.border = "1px solid #ccc";
        div.style.padding = "10px";
        div.style.margin = "5px";

        div.innerHTML = `
            <b>${word.word}</b> (${word.meaning})<br>
            習熟度: ${word.level} <br>
            回数: ${word.repetition} / 間隔: ${word.interval}日
            <br>
            <button onclick="deleteWord(${word.id})">削除</button>
        `;

        container.appendChild(div);
    });
}

async function deleteWord(id) {
    if (!confirm("削除しますか？")) return;

    await fetch(`/words/${id}`, {
        method: "DELETE"
    });

    loadWords();
}