import requests
import xml.etree.ElementTree as ET
import pandas as pd
from bs4 import BeautifulSoup


def clean_html(raw_html):
    if not raw_html:
        return ""
    return BeautifulSoup(raw_html, "html.parser").get_text(separator=" ", strip=True)


def fetch_trt(category_id, category_name):
    url = f"https://www.trthaber.com/xml_mobile.php?tur=xml_genel&kategori={category_id}&adet=100"
    print(f"TRT Haber - {category_name} verileri çekiliyor...")

    headers = {'User-Agent': 'Mozilla/5.0'}
    articles = []

    try:
        response = requests.get(url, headers=headers, timeout=10)
        root = ET.fromstring(response.content)

        # TRT Haber'de başlık, açıklama ve haber metnini birleştiriyorum.
        for item in root.findall('.//haber'):
            title = item.find('haber_manset')
            summary = item.find('haber_aciklama')
            content = item.find('haber_metni')

            title_text = title.text.strip() if title is not None and title.text else ""
            summary_text = summary.text.strip() if summary is not None and summary.text else ""
            content_text = clean_html(content.text) if content is not None and content.text else ""

            full_text = f"{title_text} {summary_text} {content_text}".strip()
            if len(full_text) > 30:
                articles.append({'text': full_text, 'category': category_name})
    except Exception as error:
        print(error)

    return articles


def fetch_haberturk(category_id, category_name):
    url = f"https://www.haberturk.com/rss/{category_id}.xml"
    print(f"Habertürk - {category_name} verileri çekiliyor...")

    headers = {'User-Agent': 'Mozilla/5.0'}
    articles = []

    try:
        response = requests.get(url, headers=headers, timeout=10)
        root = ET.fromstring(response.content)

        # RSS içindeki başlık ve açıklama alanları haber metni olarak kullanılıyor.
        for item in root.findall('.//item'):
            title = item.find('title')
            summary = item.find('description')

            title_text = title.text.strip() if title is not None and title.text else ""
            summary_text = clean_html(summary.text) if summary is not None and summary.text else ""

            full_text = f"{title_text} {summary_text}".strip()
            if len(full_text) > 30:
                articles.append({'text': full_text, 'category': category_name})
    except Exception as error:
        print(error)

    return articles


def fetch_cnnturk(category_id, category_name):
    url = f"https://www.cnnturk.com/feed/rss/{category_id}/news"
    print(f"CNN Türk - {category_name} verileri çekiliyor...")

    headers = {'User-Agent': 'Mozilla/5.0'}
    articles = []

    try:
        response = requests.get(url, headers=headers, timeout=10)
        root = ET.fromstring(response.content)

        # CNN Türk RSS kaynağından başlık ve açıklama bilgisi alınıyor.
        for item in root.findall('.//item'):
            title = item.find('title')
            summary = item.find('description')

            title_text = title.text.strip() if title is not None and title.text else ""
            summary_text = clean_html(summary.text) if summary is not None and summary.text else ""

            full_text = f"{title_text} {summary_text}".strip()
            if len(full_text) > 30:
                articles.append({'text': full_text, 'category': category_name})
    except Exception as error:
        print(error)

    return articles


def main():
    # Her kategori için üç farklı haber kaynağından veri topluyorum.
    categories = [
        ('spor', 'spor', 'spor', 'Spor'),
        ('ekonomi', 'ekonomi', 'ekonomi', 'Ekonomi'),
        ('bilim-teknoloji', 'teknoloji', 'bilim-teknoloji', 'Teknoloji'),
    ]

    all_data = []
    for trt_category, haberturk_category, cnn_category, category_name in categories:
        all_data.extend(fetch_trt(trt_category, category_name))
        all_data.extend(fetch_haberturk(haberturk_category, category_name))
        all_data.extend(fetch_cnnturk(cnn_category, category_name))

    df = pd.DataFrame(all_data)

    # Aynı haber birden fazla kaynakta geldiyse tekrarları siliyorum.
    df = df.drop_duplicates(subset=['text'])
    df.to_csv('news_dataset.csv', index=False, encoding='utf-8-sig')

    print(f"{len(df)} benzersiz haber news_dataset.csv dosyasına kaydedildi.")


if __name__ == "__main__":
    main()
