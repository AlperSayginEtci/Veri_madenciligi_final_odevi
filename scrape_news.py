import requests
import xml.etree.ElementTree as ET
import pandas as pd
from bs4 import BeautifulSoup

def clean_html(raw_html):
    if not raw_html: return ""
    return BeautifulSoup(raw_html, "html.parser").get_text(separator=" ", strip=True)

def fetch_trt(category_id, category_name):
    url = f"https://www.trthaber.com/xml_mobile.php?tur=xml_genel&kategori={category_id}&adet=100"
    print(f"Fetching TRT {category_name}...")
    headers = {'User-Agent': 'Mozilla/5.0'}
    articles = []
    try:
        res = requests.get(url, headers=headers, timeout=10)
        root = ET.fromstring(res.content)
        for item in root.findall('.//haber'):
            t = item.find('haber_manset')
            s = item.find('haber_aciklama')
            c = item.find('haber_metni')
            t_text = t.text.strip() if t is not None and t.text else ""
            s_text = s.text.strip() if s is not None and s.text else ""
            c_text = clean_html(c.text) if c is not None and c.text else ""
            ft = t_text + " " + s_text + " " + c_text
            if len(ft) > 30: articles.append({'text': ft, 'category': category_name})
    except Exception as e:
        print(e)
    return articles

def fetch_haberturk(category_id, category_name):
    url = f"https://www.haberturk.com/rss/{category_id}.xml"
    print(f"Fetching Haberturk {category_name}...")
    headers = {'User-Agent': 'Mozilla/5.0'}
    articles = []
    try:
        res = requests.get(url, headers=headers, timeout=10)
        root = ET.fromstring(res.content)
        for item in root.findall('.//item'):
            t = item.find('title')
            s = item.find('description')
            t_text = t.text.strip() if t is not None and t.text else ""
            s_text = clean_html(s.text) if s is not None and s.text else ""
            ft = t_text + " " + s_text
            if len(ft) > 30: articles.append({'text': ft, 'category': category_name})
    except Exception as e:
        print(e)
    return articles

def fetch_cnnturk(category_id, category_name):
    url = f"https://www.cnnturk.com/feed/rss/{category_id}/news"
    print(f"Fetching CNN Turk {category_name}...")
    headers = {'User-Agent': 'Mozilla/5.0'}
    articles = []
    try:
        res = requests.get(url, headers=headers, timeout=10)
        root = ET.fromstring(res.content)
        for item in root.findall('.//item'):
            t = item.find('title')
            s = item.find('description')
            t_text = t.text.strip() if t is not None and t.text else ""
            s_text = clean_html(s.text) if s is not None and s.text else ""
            ft = t_text + " " + s_text
            if len(ft) > 30: articles.append({'text': ft, 'category': category_name})
    except Exception as e:
        print(e)
    return articles

def main():
    cats = [
        ('spor', 'spor', 'spor', 'Spor'),
        ('ekonomi', 'ekonomi', 'ekonomi', 'Ekonomi'),
        ('bilim-teknoloji', 'teknoloji', 'bilim-teknoloji', 'Teknoloji')
    ] # trt, haberturk, cnn, Display Name
    
    all_data = []
    for trt_c, ht_c, cnn_c, name in cats:
        all_data.extend(fetch_trt(trt_c, name))
        all_data.extend(fetch_haberturk(ht_c, name))
        all_data.extend(fetch_cnnturk(cnn_c, name))
        
    df = pd.DataFrame(all_data)
    df = df.drop_duplicates(subset=['text'])
    df.to_csv('news_dataset.csv', index=False, encoding='utf-8-sig')
    print(f"Successfully saved {len(df)} unique articles to news_dataset.csv")

if __name__ == "__main__":
    main()
