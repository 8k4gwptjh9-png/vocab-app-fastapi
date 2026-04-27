import random

sentences = [
    "I have a pen.",
    "She likes reading books.",
    "This is an example sentence.",
    "He goes to school every day.",
    "Learning English is fun."
]

def split_sentence(sentence):
    # 記号を削除
    sentence = sentence.replace(".", "")
    
    # 空白で分割
    words = sentence.split(" ")
    
    return words


def get_random_sentence():
    sentence = random.choice(sentences)
    
    words = split_sentence(sentence)
    
    return sentence, words