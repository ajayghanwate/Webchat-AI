import requests
from bs4 import BeautifulSoup
import re

def crawl_website(url: str) -> str:
    """
    Crawls a given URL and extracts clean, visible text content.
    
    Args:
        url (str): The URL of the website to crawl.
        
    Returns:
        str: Cleaned plain text content from the website.
    """
    print(f"Starting crawl for: {url}")
    
    try:
        # Step 1: Fetch HTML content using requests
        # We perform a GET request to the provided URL.
        # A simple header is added to mimic a browser request to avoid some basic bot protections.
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status() # Raise an exception for bad status codes (4xx, 5xx)
        
        html_content = response.text
        
        # Step 2: Parse HTML using BeautifulSoup
        # lxml is generally faster, but html.parser is built-in. Let's use html.parser for simplicity/compatibility.
        soup = BeautifulSoup(html_content, 'html.parser')
        # Remove unwanted sections that add noise
        for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
            tag.decompose()

        # Remove unwanted sections that add noise


        # Step 3: Remove unwanted elements
        # We strip out scripts, styles, navigation, headers, and footers as they usually don't contain 
        # the core content relevant for a chatbot RAG system.
        unwanted_tags = ['script', 'style', 'nav', 'footer', 'header', 'aside', 'noscript']
        for tag in unwanted_tags:
            for element in soup.find_all(tag):
                element.decompose() # Completely remove the tag and its contents
        
        # Step 4: Extract visible text
        # get_text() retrieves all text within the remaining tags.
        # separator=' ' ensures text doesn't mush together where tags were.
        text = soup.get_text(separator=' ')
        
        # Step 5: Clean extra spaces and newlines
        # Replace multiple whitespace characters (newlines, tabs, spaces) with a single space
        clean_text = re.sub(r'\s+', ' ', text)
        
        # Strip leading/trailing whitespace
        clean_text = clean_text.strip()
        
        print("Crawl completed successfully.")
        
        # Step 6: Return clean plain text
        return clean_text

    except requests.exceptions.RequestException as e:
        print(f"Error fetching the URL: {e}")
        return ""
    except Exception as e:
        print(f"An error occurred during crawling: {e}")
        return ""

if __name__ == "__main__":
    # Simple test to verify functionality when running this file directly
    test_url = "https://example.com"
    print(f"Testing crawler with {test_url}...")
    result = crawl_website(test_url)
    print("\n--- Extracted Text ---\n")
    print(result)
    print("\n----------------------\n")
