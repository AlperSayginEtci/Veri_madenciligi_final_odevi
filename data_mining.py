import pandas as pd
import string
import re
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report
import nltk
from nltk.corpus import stopwords


# Türkçe stopword listesini indirip hazırlıyorum.
nltk.download('stopwords', quiet=True)
stop_words = set(stopwords.words('turkish'))


def clean_text(text):
    if not isinstance(text, str):
        return ""

    # Metni modelin daha rahat işlemesi için sadeleştiriyorum.
    text = text.lower()
    text = re.sub(f"[{re.escape(string.punctuation)}0-9]", " ", text)
    text = re.sub(r'\s+', ' ', text).strip()

    # Çok sık geçen ve kategori ayırt etmeyen kelimeleri çıkarıyorum.
    words = text.split()
    words = [word for word in words if word not in stop_words and len(word) > 2]
    return " ".join(words)


def main():
    print("Veri seti yükleniyor...")
    try:
        df = pd.read_csv('news_dataset.csv')
    except FileNotFoundError:
        print("news_dataset.csv bulunamadı! Önce scrape_news.py çalıştırılmalı.")
        return

    print(f"Toplam {len(df)} kayıt bulundu.")
    print("Kategori dağılımı:\n", df['category'].value_counts())

    print("\nMetinler temizleniyor (noktalama, sayılar ve stopwords siliniyor)...")
    df['cleaned_text'] = df['text'].apply(clean_text)

    # Temizleme sonrası boş kalan metinleri değerlendirmeye almıyorum.
    df = df[df['cleaned_text'].str.len() > 0]

    # X haber metinlerini, y ise haber kategorilerini temsil ediyor.
    X = df['cleaned_text']
    y = df['category']

    print("TF-IDF vektörizasyonu yapılıyor...")
    vectorizer = TfidfVectorizer(max_features=5000)
    X_tfidf = vectorizer.fit_transform(X)

    # Verinin %80'i eğitim, %20'si test için ayrılıyor.
    X_train, X_test, y_train, y_test = train_test_split(
        X_tfidf, y, test_size=0.2, random_state=42
    )
    print(f"Eğitim seti boyutu: {X_train.shape[0]}, Test seti boyutu: {X_test.shape[0]}")

    # Üç farklı sınıflandırma modeli aynı veri üzerinde karşılaştırılıyor.
    models = {
        "Naive Bayes": MultinomialNB(),
        "kNN": KNeighborsClassifier(n_neighbors=5),
        "Karar Agaclari": DecisionTreeClassifier(random_state=42),
    }

    results = []

    for name, model in models.items():
        print(f"\n{'=' * 40}")
        print(f"{name} modeli eğitiliyor...")

        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)

        acc = accuracy_score(y_test, y_pred)
        results.append({'Model': name, 'Accuracy': acc})

        print(f"{name} doğruluk oranı (Accuracy): {acc:.4f}")
        print("\nSınıflandırma raporu:\n", classification_report(y_test, y_pred))

        # Hangi sınıfların karıştığını görmek için karmaşıklık matrisi kaydediliyor.
        cm = confusion_matrix(y_test, y_pred)
        plt.figure(figsize=(8, 6))
        sns.heatmap(
            cm,
            annot=True,
            fmt='d',
            cmap='Blues',
            xticklabels=model.classes_,
            yticklabels=model.classes_,
        )
        plt.title(f'{name} - Karmaşıklık Matrisi (Confusion Matrix)')
        plt.ylabel('Gerçek Sınıf')
        plt.xlabel('Tahmin Edilen Sınıf')
        plt.tight_layout()
        plt.savefig(f'{name.replace(" ", "_").lower()}_cm.png')
        plt.close()

    print(f"\n{'=' * 40}")
    print("Sonuçların karşılaştırmalı özeti:")
    results_df = pd.DataFrame(results)
    print(results_df.sort_values(by='Accuracy', ascending=False).to_string(index=False))


if __name__ == "__main__":
    main()
