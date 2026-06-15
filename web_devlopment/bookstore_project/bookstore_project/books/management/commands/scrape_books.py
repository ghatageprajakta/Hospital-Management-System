import requests
import time
import re  
from bs4 import BeautifulSoup
from django.core.management.base import BaseCommand
from django.utils.text import slugify
from books.models import Category, Book


BASE_URL  = "https://books.toscrape.com"

RATING_MAP = {
    "One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5
}

def get_categories(soup):
    categories = []
    nav = soup.find("ul", class_="nav-list")
    if nav:
        inner = nav.find("li")
        if inner:
            for li in inner.find("ul").find_all("li"):
                a    = li.find("a")
                name = a.text.strip()
                url  = BASE_URL + "/" + a["href"]
                categories.append({"name": name, "url": url})
    return categories

def get_book_detail(book_url):
    try:
        res  = requests.get(book_url, timeout=10)
        soup = BeautifulSoup(res.text, "html.parser")

        desc        = ""
        article     = soup.find("article", class_="product_page")
        if article:
            p = article.find("p", recursive=False)
            if p:
                desc = p.text.strip()

        upc   = ""
        table = soup.find("table", class_="table-striped")
        if table:
            upc = table.find("td").text.strip()

        return {"description": desc, "upc": upc}

    except Exception:
        return {"description": "", "upc": ""}

def scrape_category_books(category_obj, category_url, stdout):
    page_url = category_url
    count    = 0

    while page_url:
        res  = requests.get(page_url, timeout=10)
        soup = BeautifulSoup(res.text, "html.parser")

        for article in soup.select("article.product_pod"):
            title        = article.h3.a["title"]
            price_text   = article.select_one(".price_color").text
            
            
            cleaned_price = re.sub(r'[^\d.]', '', price_text)
            price        = float(cleaned_price)
            
            rating_word  = article.find("p", class_="star-rating")["class"][1]
            rating       = RATING_MAP.get(rating_word, 1)
            in_stock     = "in stock" in article.select_one(
                               ".availability").text.strip().lower()
            img_src      = article.find("img")["src"]
            image_url    = BASE_URL + "/" + img_src.replace("../../", "")
            relative_url = article.h3.a["href"]
            book_url     = (BASE_URL + "/catalogue/"
                            + relative_url.replace("../../catalogue/", ""))

            detail = get_book_detail(book_url)

            # DB madhye save — duplicate asla tar update karo
            book, created = Book.objects.update_or_create(
                title    = title,
                category = category_obj,
                defaults = {
                    "price"      : price,
                    "rating"     : rating,
                    "in_stock"   : in_stock,
                    "image_url"  : image_url,
                    "book_url"   : book_url,
                    "description": detail["description"],
                    "upc"        : detail["upc"],
                }
            )
            count += 1
            status = "created" if created else "updated"
            stdout.write(f"    [{status}] {title[:50]}")
            time.sleep(0.3)

        # Pagination
        next_btn = soup.find("li", class_="next")
        if next_btn:
            next_href = next_btn.find("a")["href"]
            base_dir  = category_url.rsplit("/", 1)[0]
            page_url  = base_dir + "/" + next_href
        else:
            page_url  = None

    return count

class Command(BaseCommand):
    help = "Scrape all books from books.toscrape.com and save to database"

    def add_arguments(self, parser):
        parser.add_argument(
            '--limit',
            type=int,
            default=None,
            help='Test sathi kitya categories scrape karaycha (e.g. --limit 2)'
        )

    def handle(self, *args, **options):
        limit = options.get('limit')

        self.stdout.write("=" * 55)
        self.stdout.write("  BOOK SCRAPER — books.toscrape.com")
        self.stdout.write("=" * 55)

        res  = requests.get(BASE_URL, timeout=10)
        soup = BeautifulSoup(res.text, "html.parser")

        categories = get_categories(soup)

        if not categories:
            self.stdout.write(self.style.ERROR("Categories sapat nahi!"))
            return

        if limit:
            categories = categories[:limit]
            self.stdout.write(f"[i] Test mode: {limit} categories")

        total_books = 0

        for i, cat in enumerate(categories, 1):
            self.stdout.write(f"\n[{i}/{len(categories)}] {cat['name']}")

            category_obj, _ = Category.objects.get_or_create(
                name     = cat["name"],
                defaults = {"slug": slugify(cat["name"])}
            )

            count = scrape_category_books(
                category_obj, cat["url"], self.stdout
            )
            total_books += count
            self.stdout.write(
                self.style.SUCCESS(f"    → {count} books saved.")
            )

        self.stdout.write("\n" + "=" * 55)
        self.stdout.write(
            self.style.SUCCESS(f"  Done! Total books: {total_books}")
        )
        self.stdout.write("=" * 55)
