from playwright.sync_api import sync_playwright
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
import json


def run():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        try:
            context = browser.new_context()
            page = context.new_page()
            page.goto("https://ekantipur.com")

            # Handling pop-up if it exists
            try:
                if page.is_visible("div.image > i.icon-close", timeout=2000):
                    page.click("div.image > i.icon-close")
                    print("Closed pop-up.")
            except Exception:
                # If the pop-up is not present, just continue
                pass

            # Clicking on the entertainment news category in the nav bar
            page.click("text=मनोरञ्जन")
            category = page.locator("div.catName").text_content().strip()

            # Scrolling down the page to load more articles since the images were not loading initially
            def scroll_page(page, times=3, delay=1000):
                """Scroll down the page `times` times with `delay` ms between scrolls."""
                for _ in range(times):
                    page.evaluate("window.scrollBy(0, window.innerHeight);")
                    page.wait_for_timeout(delay)
            scroll_page(page)

            page.locator("article")
            cards = page.locator("article")
            total_cards = cards.count()
            print(f"Total article cards found: {total_cards}")

            # Function to safely get the text and attribute of the elements in case of null values
            def safe_text(locator, timeout_ms: int = 1000):
                try:
                    return locator.first.text_content(timeout=timeout_ms)
                except PlaywrightTimeoutError:
                    return None

            def safe_attr(locator, name: str, timeout_ms: int = 1000):
                try:
                    return locator.first.get_attribute(name, timeout=timeout_ms)
                except PlaywrightTimeoutError:
                    return None

            # Getting the top 5 articles
            top_count = min(total_cards, 5)
            entertainment_articles = []
            for i in range(top_count):
                card = cards.nth(i)
                title = safe_text(card.locator("h2 > a"))
                img = safe_attr(card.locator("div.image img"), "src")
                author = safe_text(card.locator('a[href*="/author/"]'))
                entertainment_articles.append(
                    {"title": title, "image_url": img, "category": category, "author": author})
                print(
                    f"Article {i+1}: \n {title} \n - {img} - \n {category} \n {author} \n")

            # Getting the cartoon of the day
            cartoons = []
            page.click("div.logo img")
            cartoon = page.locator("div.cartoon-section")
            image = safe_attr(cartoon.locator("img"), "src")
            caption = safe_text(cartoon.locator("p.cartoon-caption"))
            # Getting the title and author from the caption
            if caption and "-" in caption:
                title, author = caption.split("-", 1)
                title = title.strip()
                author = author.strip()
            else:
                title = caption.strip() if caption else ""
                author = ""
            print(f"Cartoon: \n {title} \n {author} \n {image} \n")
            cartoons.append(
                {"title": title, "image_url": image, "author": author})

        finally:
            browser.close()

    # Saving the data to a json file
    output_data = {
        "entertainment_news": entertainment_articles,
        "cartoon_of_the_day": cartoons
    }
    with open("output.json", "w", encoding="utf-8") as f:
        json.dump(output_data, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    run()
