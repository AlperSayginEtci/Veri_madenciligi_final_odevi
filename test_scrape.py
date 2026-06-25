import requests
import xml.etree.ElementTree as ET

def test_rss():
    url = "https://www.trthaber.com/xml_mobile.php?tur=xml_genel&kategori=spor&adet=1"
    try:
        response = requests.get(url, timeout=10)
        print("Status Code:", response.status_code)
        if response.status_code == 200:
            root = ET.fromstring(response.content)
            haber = root.find('.//haber')
            if haber is not None:
                for child in haber:
                    print(f"{child.tag}: {child.text}")
    except Exception as e:
        print("Error:", e)

if __name__ == "__main__":
    test_rss()
